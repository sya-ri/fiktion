import { defineConfig } from 'vitepress'

export default defineConfig({
  title: 'Fiktion',
  description: 'Generate Kotlin Multiplatform test data from constructors and factories. Control individual properties with type-checked rules.',
  lang: 'en-US',
  sitemap: { hostname: 'https://fiktion.s7a.dev' },
  themeConfig: {
    search: { provider: 'local' },
    socialLinks: [{ icon: 'github', link: 'https://github.com/sya-ri/fiktion' }],
    nav: [
      { text: 'Guide', link: '/getting-started' },
      { text: 'Agent skill', link: '/agents' },
      { text: 'API', link: '/api/', target: '_self' },
      { text: 'Changelog', link: '/changelog' },
    ],
    sidebar: [
      {
        text: 'Writing tests',
        items: [
          { text: 'Your first test', link: '/getting-started' },
          { text: 'Shape test data', link: '/rules' },
          { text: 'Generator settings', link: '/generators' },
          { text: 'Constructors and factories', link: '/types' },
        ],
      },
      {
        text: 'Integrations',
        items: [
          { text: 'Add-ons', link: '/addons' },
          { text: 'Detekt rules', link: '/detekt' },
          { text: 'Agent skill', link: '/agents' },
        ],
      },
      {
        text: 'Reference',
        items: [
          { text: 'Troubleshooting', link: '/troubleshooting' },
          { text: 'API reference', link: '/api/', target: '_self' },
          { text: 'Changelog', link: '/changelog' },
        ],
      },
    ],
    footer: {
      message: 'Released under the <a href="https://github.com/sya-ri/fiktion/blob/main/LICENSE">MIT License</a>.',
    },
  },
})
