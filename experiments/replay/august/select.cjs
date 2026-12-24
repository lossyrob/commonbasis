// Inspect two pinned releases of actions/upload-artifact without starting a job.
// Only the bundled search module runs. No CI context or remote service needed.
'use strict'
const fs = require('node:fs')
const path = require('node:path')
const crypto = require('node:crypto')
const os = require('node:os')
const assert = require('node:assert/strict')

const [old, current] = process.argv.slice(2)
if (!current) throw Error('Pass unpacked v4.3.6 and v4.4.0 directories')
const digests = {
  '4.3.6': {
    upload: 'f844097046c755b51c974fa801b6d5588aaeed38261e778e81684b703f0bec15',
    merge: '652356d98373729be2174ba33de9f920d8efe9fe89a0ba4ea90bce5f8d9bc8ff'
  },
  '4.4.0': {
    upload: '0d346a44e3aa9cded185ae31020e11274cae681e61c2539c9cbf430020a7e871',
    merge: '26dd3c808ee79f09c80bac5440e666d499472fe679b9b3b9eee517457bd3f114'
  }
}
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'august-'))
const start = process.cwd()
function load(version, source, task) {
  const js = fs.readFileSync(path.join(source, 'dist', task, 'index.js'), 'utf8')
  assert.equal(crypto.createHash('sha256').update(js).digest('hex'), digests[version][task])
  const entry = task === 'upload' ? 36664 : 96654
  const from = 'var __webpack_exports__ = __nccwpck_require__(' + entry + ');'
  assert.equal(js.split(from).length, 2)
  const output = path.join(tmp, version + '-' + task + '.cjs')
  fs.writeFileSync(output, js.replace(from, 'var __webpack_exports__ = __nccwpck_require__(8725);'))
  return require(output).findFilesToUpload
}
async function observe(version, source) {
  const upload = load(version, source, 'upload')
  const merge = load(version, source, 'merge')
  const work = path.join(tmp, 'desk' + version)
  fs.mkdirSync(work)
  process.chdir(work)
  const shards = ['.coverage.-830-51', '.coverage.-831-52']
  const dist = '.jupyter_releaser_checkout/dist'
  const files = [
    ...shards, '.unrelated',
    'ui-tests/playwright-report/index.html',
    dist + '/example.whl', dist + '/example.tar.gz', dist + '/.irrelevant',
    'dist/example.tar.gz'
  ]
  for (const name of files) {
    fs.mkdirSync(path.dirname(name), {recursive: true})
    fs.writeFileSync(name, 'sample')
  }
  async function search(fn, query, option) {
    const hit = await fn(query, option)
    return hit.filesToUpload.map(f => path.relative(hit.rootDirectory, f)
      .split(path.sep).join('/')).sort()
  }
  const result = {}
  for (const [label, query] of [
    ['display', 'ui-tests/playwright-report'], ['notebook', dist],
    ['lab', dist + '/*.*'], ['sdist', 'dist/*.tar.gz']
  ]) {
    result[label] = {default: await search(upload, query, undefined)}
    if (version !== '4.3.6') result[label].opt_in = await search(upload, query, true)
  }
  const options = version === '4.3.6' ? [undefined] : [false, true]
  const archive = 'merge-artifactABC123'
  result.transfer = []
  for (const sender of options) {
    const sent = await search(upload, '.coverage.*', sender)
    fs.mkdirSync(archive)
    for (const file of sent) fs.copyFileSync(file, path.join(archive, file))
    for (const collector of options) {
      // The real merger errors when there are no source artifacts.
      const merged = sent.length ? await search(merge, archive, collector) : null
      result.transfer.push({sender: Boolean(sender), collector: Boolean(collector), sent, merged})
    }
    fs.rmSync(archive, {recursive: true})
  }
  process.chdir(start)
  return result
}
async function main() {
  const data = {}
  try {
    data['4.3.6'] = await observe('4.3.6', old)
    data['4.4.0'] = await observe('4.4.0', current)
    const body = JSON.stringify(data, null, 2) + '\n'
    if (process.argv[4]) fs.writeFileSync(process.argv[4], body, {flag: 'wx'})
    else process.stdout.write(body)
  } finally {
    process.chdir(start)
    fs.rmSync(tmp, {recursive: true, force: true})
  }
}
main().catch(err => { console.error(err); process.exitCode = 1 })
