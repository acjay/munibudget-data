import { cloudflareTest } from '@cloudflare/vitest-plugin'
import { defineConfig } from 'vitest/config'

export default defineConfig({
  plugins: [
    cloudflareTest({
      // The tests give a stand-in for the model, which has no local version.
      remoteBindings: false,
      wrangler: { configPath: './wrangler.jsonc' },
      miniflare: {
        bindings: { ACCESS_TOKEN: 'test-token-'.padEnd(40, 'x'), SUBMIT_PASSWORD: 'test-password-'.padEnd(24, 'x') },
      },
    }),
  ],
})
