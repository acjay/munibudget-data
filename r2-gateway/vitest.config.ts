import { cloudflareTest } from '@cloudflare/vitest-plugin'
import { defineConfig } from 'vitest/config'

export default defineConfig({
  plugins: [
    cloudflareTest({
      wrangler: { configPath: './wrangler.jsonc' },
      miniflare: {
        bindings: { ACCESS_TOKEN: 'test-token-'.padEnd(40, 'x'), SUBMIT_PASSWORD: 'test-password-'.padEnd(24, 'x') },
      },
    }),
  ],
})
