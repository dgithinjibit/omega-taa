import { defineConfig, loadEnv } from 'vite';

export default defineConfig(({ mode }) => {
  const apiToken = loadEnv(mode, process.cwd(), '').EDUCATION_API_TOKEN;

  if (!apiToken) {
    console.warn('EDUCATION_API_TOKEN is unset; proxied API requests will be rejected.');
  }

  return {
    server: {
      proxy: {
        '/api': {
          target: process.env.EDUCATION_API_URL ?? 'http://localhost:8000',
          configure: (proxy) => {
            if (apiToken) {
              proxy.on('proxyReq', (proxyRequest) => {
                proxyRequest.setHeader('Authorization', `Bearer ${apiToken}`);
              });
            }
          },
        },
      },
    },
  };
});
