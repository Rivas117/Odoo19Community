declare module "models" {
    export interface Thread {
        fetchThreadData: (requestList: string[], param0: { env: OdooEnv }) => Promise<void>;
    }
}
