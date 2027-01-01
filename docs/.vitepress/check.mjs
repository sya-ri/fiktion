import { cp, readdir, readFile, writeFile } from 'node:fs/promises'
import { parse } from 'parse5'

const site = 'docs/.vitepress/dist'
const origin = 'https://fiktion.s7a.dev'
const withApi = process.argv.includes('--with-api')

if (withApi) {
  const source = 'build/dokka/html'
  const api = await readFile(`${source}/index.html`, 'utf8')
  if (!api.includes('fiktion-')) throw new Error('Missing modules in the Dokka index')
  const { version } = JSON.parse(await readFile(`${source}/version.json`, 'utf8'))
  const history = await readdir('build/dokka/olderVersions')
  for (const older of history) {
    const prefix = `older/${older}`
    const oldIndex = await readFile(`${source}/${prefix}/index.html`, 'utf8')
    const metadata = JSON.parse(await readFile(`${source}/${prefix}/version.json`, 'utf8'))
    if (metadata.version !== older || version === older ||
        !api.includes(`href="${prefix}/index.html"`) || !oldIndex.includes('href="../../index.html"')) {
      throw new Error(`Broken Dokka version selector for ${older}`)
    }
  }
  await cp(source, `${site}/api`, { recursive: true })

  // Dokka links every API page back to its version's module index.
  for (const dir of ['', ...history.map(v => `older/${v}/`)]) {
    const index = `${site}/api/${dir}index.html`
    const html = await readFile(index, 'utf8')
    const link = '<div class="breadcrumbs"><a href="/">Latest Fiktion guides</a></div>'
    const linked = html.replace('<div class="breadcrumbs"></div>', link)
    if (!linked.includes(link)) throw new Error(`Missing guide link in ${index}`)
    await writeFile(index, linked)
  }
}

// VitePress resolves Markdown links. Also check the rendered navigation, fragments and README.
const files = new Set((await readdir(site, { recursive: true })).map(file => file.replaceAll('\\', '/')))
const pages = new Map()
for (const file of files) {
  if (!file.endsWith('.html') || file.startsWith('api/')) continue
  const ids = new Set()
  const links = new Set()
  function visit(node) {
    for (const { name, value } of node.attrs ?? []) {
      if (name === 'id') ids.add(value)
      if (name === 'href' || name === 'src') links.add(value)
    }
    for (const child of node.childNodes ?? []) visit(child)
  }
  visit(parse(await readFile(`${site}/${file}`, 'utf8')))
  pages.set(file, { ids, links })
}

const errors = new Set()
function check(from, link) {
  const url = new URL(link, `${origin}/${from}`)
  if (url.origin !== origin || (!withApi && url.pathname === '/api/')) return
  const file = decodeURIComponent(url.pathname.slice(1)) + (url.pathname.endsWith('/') ? 'index.html' : '')
  const id = decodeURIComponent(url.hash.slice(1))
  if (!files.has(file) || (id && !pages.get(file)?.ids.has(id))) errors.add(`${from} -> ${link}`)
  return file
}

const reachable = new Set(['index.html'])
for (const file of reachable) {
  for (const link of pages.get(file).links) {
    const target = check(file, link)
    if (pages.has(target)) reachable.add(target)
  }
}
for (const file of pages.keys()) {
  if (file !== '404.html' && !reachable.has(file)) errors.add(`Unlinked page: ${file}`)
}
const readme = await readFile('README.md', 'utf8')
for (const [, link] of readme.matchAll(/\]\((https:\/\/[^)\s]+)\)/g)) check('README.md', link)

if (errors.size) throw new Error([...errors].join('\n'))
console.log(`Verified ${reachable.size} pages and the README${withApi ? ' with Dokka' : ''}.`)
