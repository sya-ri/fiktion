import { existsSync } from 'node:fs'
import { access, cp, mkdir, readFile, readdir } from 'node:fs/promises'
import { basename, join } from 'node:path'

const [published, current] = process.argv.slice(2)
if (!published || !current) throw new Error('Expected a Pages checkout and the current Gradle version')

// Before the guides were added, the Dokka site occupied the entire branch.
const root = existsSync(join(published, 'version.json')) ? published : join(published, 'api')
const output = 'build/dokka/olderVersions'
await mkdir(output, { recursive: true })
if ((await readdir(output)).length) throw new Error(`Start with an empty ${output}`)

async function collect(dir, expected) {
  const { version } = JSON.parse(await readFile(join(dir, 'version.json'), 'utf8'))
  if (!/^\d+\.\d+\.\d+([.+-][\w.-]+)?$/.test(version) || (expected && expected !== version)) {
    throw new Error(`Unexpected version in ${dir}/version.json`)
  }
  await access(join(dir, 'index.html'))
  if (version === current) return

  await cp(dir, join(output, version), {
    recursive: true,
    errorOnExist: true,
    force: false,
    filter: file => !['.git', 'CNAME', '.nojekyll', 'older'].includes(basename(file)),
  })
}

await collect(root)
for (const version of await readdir(join(root, 'older'))) {
  await collect(join(root, 'older', version), version)
}
console.log(`Prepared ${(await readdir(output)).length} older API versions for ${current}.`)
