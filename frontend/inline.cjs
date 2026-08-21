// 把 Vite 构建的 dist 内联成单个 HTML 文件（所有 JS/CSS 内联），双击即可打开。
const fs = require('fs')
const path = require('path')

const distDir = path.join(__dirname, 'dist')
const htmlPath = path.join(distDir, 'index.html')
let html = fs.readFileSync(htmlPath, 'utf8')

// 内联 JS (type=module)
html = html.replace(/<script[^>]*\ssrc="([^"]+)"[^>]*>\s*<\/script>/g, (m, src) => {
  const rel = src.replace(/^[./]+/, '').replace(/^\/+/, '')
  const p = path.join(distDir, rel)
  const code = fs.readFileSync(p, 'utf8')
  return `<script type="module">\n${code}\n</script>`
})

// 内联 CSS
html = html.replace(/<link[^>]*\shref="([^"]+)"[^>]*>/g, (m, href) => {
  if (!/\.css$/.test(href)) return m
  const rel = href.replace(/^[./]+/, '').replace(/^\/+/, '')
  const p = path.join(distDir, rel)
  const css = fs.readFileSync(p, 'utf8')
  return `<style>\n${css}\n</style>`
})

const outPath = path.join(__dirname, '..', 'Recall_网站.html')
fs.writeFileSync(outPath, html)

const leftJs = (html.match(/src="[^"]+"/g) || []).length
const leftCss = (html.match(/href="[^"]+\.css"/g) || []).length
console.log('written ->', outPath)
console.log('size ->', (fs.statSync(outPath).size / 1024).toFixed(1), 'KB')
console.log('remaining external script src:', leftJs, '| css href:', leftCss)
