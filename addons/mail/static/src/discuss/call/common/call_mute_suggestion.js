import { CallSuggestionTooltip } from "@mail/discuss/call/common/call_suggestion_tooltip";
import { onChange } from "@mail/utils/common/misc";

import { _t } from "@web/core/l10n/translation";

export const MUTE_SUGGESTION_CONFIG = {
    armingDelay: 1300,
    activeDuration: 4000,
    cooldownDuration: 60000,
};

export function setupMuteSuggestion(store) {
    const rtc = store.env.services["discuss.rtc"];
    const session = rtc.selfSession;
    const popoverService = store.env.services.popover;

    if (!session || !popoverService) {
        return () => {};
    }

    let timers = {};
    let closePopover, dismissed;

    onChange(session, ["isTalking", "is_muted"], () => {
        if (!session.is_muted) {
            cleanup();
            dismissed = undefined;
            return;
        }
        if (timers.cooldown || dismissed || closePopover) {
            return;
        }
        if (session.isMute && session.isTalking) {
            if (!timers.arming) {
                timers.arming = setTimeout(showSuggestion, MUTE_SUGGESTION_CONFIG.armingDelay);
            }
        } else {
            if (timers.arming) {
                clearTimeout(timers.arming);
                timers.arming = null;
            }
        }
    });

    function startCooldown() {
        timers.display = setTimeout(() => {
            closePopover?.();
            closePopover = undefined;
            timers.display = null;
            timers.cooldown = setTimeout(() => {
                timers.cooldown = null;
            }, MUTE_SUGGESTION_CONFIG.cooldownDuration);
        }, MUTE_SUGGESTION_CONFIG.activeDuration);
    }

    function showSuggestion() {
        timers.arming = null;
        const target = document.querySelector(
            ".o-discuss-CallActionList .o-discuss-callAction-Mute"
        );
        if (target) {
            closePopover = popoverService.add(
                target,
                CallSuggestionTooltip,
                {
                    text: _t("Are you talking? Your mic is off. Click the mic to turn it on."),
                    onDismiss: () => {
                        dismissed = true;
                        cleanup();
                    },
                },
                { position: "top-middle" }
            );
        } else {
            rtc.addCallNotification({
                id: "mute_suggestion",
                text: _t("Are you talking? Your mic is off. Unmute to speak."),
                delay: 4000,
            });
        }
        startCooldown();
    }

    function cleanup() {
        Object.values(timers).forEach(clearTimeout);
        timers = {};
        closePopover?.();
        closePopover = undefined;
    }

    return cleanup;
}
