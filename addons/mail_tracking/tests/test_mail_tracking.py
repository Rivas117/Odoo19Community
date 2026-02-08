# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import fields
from odoo.addons.mail.tests.common import MailCommon


class TestMailTracking(MailCommon):

    def test_mail_tracking_values_are_created_correctly(self):
        self.test_partner = self.env['res.partner'].create({
            'country_id': self.env.ref('base.be').id,
            'email': 'test.partner@test.example.com',
            'name': 'Test Partner',
            'phone': '0456001122',
        })
        test_record = self.env['mail.test.track.all'].create({
            'company_id': self.env.company.id,
        })
        self.flush_tracking()
        self.assertEqual(test_record.currency_id, self.env.ref('base.USD'))
        messages = test_record.message_ids
        today = fields.Date.today()
        today_dt = fields.Datetime.to_datetime(today)
        now = fields.Datetime.now()

        test_record.write({
            'boolean_field': True,
            'char_field': 'char_value',
            'date_field': today,
            'datetime_field': now,
            'float_field': 3.22,
            'float_field_with_digits': 3.00001,
            'html_field': '<p>Html Value</p>',
            'integer_field': 42,
            'many2one_field_id': self.test_partner.id,
            'monetary_field': 42.42,
            'selection_field': 'first',
            'text_field': 'text_value',
        })

        self.flush_tracking()

        new_message = test_record.message_ids - messages
        self.assertEqual(len(new_message), 1, 'Should have generated a tracking value')

        tracking_values = {tv.field_id.name: tv for tv in new_message.tracking_value_ids}

        tracking_value_list = [
            ('boolean_field', 'integer', False, True),
            ('char_field', 'char', False, 'char_value'),
            ('date_field', 'datetime', False, today_dt),
            ('datetime_field', 'datetime', False, now),
            ('float_field', 'float', 0, 3.22),
            ('float_field_with_digits', 'float', 0, 3.00001),
            ('integer_field', 'integer', 0, 42),
            ('many2one_field_id', 'char', '', self.test_partner.display_name),
            ('monetary_field', 'float', 0.0, 42.42),
            ('selection_field', 'char', '', 'FIRST'),
            ('text_field', 'text', False, 'text_value'),
        ]

        for field_name, field_type, old, new in tracking_value_list:
            tracking = tracking_values[field_name]
            old_attr = f'old_value_{field_type}'
            new_attr = f'new_value_{field_type}'

            self.assertEqual(getattr(tracking, old_attr), old,
                             f"Old value mismatch for field '{field_name}'")
            self.assertEqual(getattr(tracking, new_attr), new,
                             f"New value mismatch for field '{field_name}'")

        self.assertEqual(len(tracking_values), len(tracking_value_list),
                         "Tracking values count mismatch")
