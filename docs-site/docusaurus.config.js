// @ts-check
// The NLP Suite's documentation: the TIPS and the wiki, one page each (sync.py writes docs/ from them).
import {themes as prismThemes} from 'prism-react-renderer';

// DOCS_SITE_OFFLINE=1 builds the copy the zip carries, opened from disk (file://) by the TIPS menus when the site cannot
// be reached: the hash router (a page is index.html#/tools/...), paths from the build's own folder, no search (the
// local search plugin fails a hash-router build) and no "Edit this page" (it needs GitHub)
const offline = process.env.DOCS_SITE_OFFLINE === '1';

/** @type {import('@docusaurus/types').Config} */
const config = {
  title: 'NLP Suite documentation',
  tagline: 'Text analysis for the social sciences and humanities',
  favicon: 'img/favicon.ico',
  ...(offline ? {future: {experimental_router: 'hash'}} : {}),
  // where the site is served: the docs-site workflow sets these from the repository's Pages address, so a fork's copy
  // works too; the app's TIPS menus open nlp-suite.github.io/NLP-Suite/ (TIPS_site_util.SITE_URL)
  url: process.env.DOCS_SITE_URL || 'https://nlp-suite.github.io',
  baseUrl: offline ? '/' : process.env.DOCS_SITE_BASE_URL || '/NLP-Suite/',
  organizationName: 'NLP-Suite',
  projectName: 'NLP-Suite',
  onBrokenLinks: 'throw',
  clientModules: offline ? ['./src/offline/scroll-to-section.js'] : [],
  // the TIPS are plain Markdown with some HTML (<br> in tables, <sup>): read .md as CommonMark, not MDX
  markdown: {format: 'detect', hooks: {onBrokenMarkdownLinks: 'throw'}},
  i18n: {defaultLocale: 'en', locales: ['en']},
  presets: [
    [
      'classic',
      /** @type {import('@docusaurus/preset-classic').Options} */
      ({
        docs: {routeBasePath: '/', sidebarPath: './sidebars.js', showLastUpdateTime: true},
        blog: false,
        theme: {customCss: './src/css/custom.css'},
      }),
    ],
  ],
  // search that is built with the site: no outside service, and it works offline
  themes: offline
    ? []
    : [
        [
          '@easyops-cn/docusaurus-search-local',
          {hashed: true, indexDocs: true, indexBlog: false, docsRouteBasePath: '/', highlightSearchTermsOnTargetPage: true, searchResultLimits: 10},
        ],
      ],
  themeConfig:
    /** @type {import('@docusaurus/preset-classic').ThemeConfig} */
    ({
      // one section open at a time: opening another closes the last, so a jump to a page in another section
      // (from search, a link, a tab) shows that section and not the one you were reading
      docs: {sidebar: {autoCollapseCategories: true}},
      // light only, as the NLP Suite's windows are (GUI_theme_util)
      colorMode: {defaultMode: 'light', disableSwitch: true, respectPrefersColorScheme: false},
      navbar: {
        title: 'Documentation',
        logo: {alt: 'NLP Suite', src: 'img/nlp-suite-logo.png'},
        items: [
          {type: 'docSidebar', sidebarId: 'start', position: 'left', label: 'Get started'},
          {type: 'docSidebar', sidebarId: 'tools', position: 'left', label: 'Tools'},
          {type: 'docSidebar', sidebarId: 'ideas', position: 'left', label: 'Ideas'},
          {type: 'docSidebar', sidebarId: 'reference', position: 'left', label: 'Reference'},
          ...(offline ? [] : [{type: 'search', position: 'right'}]),
          {href: 'https://github.com/NLP-Suite/NLP-Suite/releases', label: 'Releases', position: 'right'},
          {href: 'https://github.com/NLP-Suite/NLP-Suite', label: 'GitHub', position: 'right'},
        ],
      },
      footer: {style: 'light', copyright: 'NLP Suite. Each TIPS page opens from the TIPS menu of the tool it is about, online or offline.'},
      prism: {theme: prismThemes.github, additionalLanguages: ['python', 'bash']},
    }),
};

export default config;
