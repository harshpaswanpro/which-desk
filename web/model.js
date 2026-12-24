// The learned model, as src/desk/model.py uses it. tests/test_desk.py checks that both agree.
export function pieces(text) {
  const w = (text.toLowerCase().match(/[a-z]+|\d+/g) ?? []).map(x => /^\d/.test(x) ? '0' : x), out = w.map(x => 'w ' + x); for (let i = 1; i < w.length; i++) out.push(`p ${w[i - 1]} ${w[i]}`)
  for (const x of w) { const y = `<${x}>`; for (const n of [3, 4]) for (let i = 0; i + n <= y.length; i++) out.push('c ' + y.slice(i, i + n)) } return out
}
export function choose(m, text) {
  const have = [...new Set(pieces(text))].filter(p => Object.hasOwn(m.idf, p)), n = Math.sqrt(have.reduce((s, p) => s + m.idf[p] ** 2, 0)) || 1, s = m.bias.map((b, k) => b + have.reduce((t, p) => t + m.weights[p][k], 0) / n), top = Math.max(...s), e = s.map(x => Math.exp(x - top)), k = s.indexOf(top)
  const why = have.filter(p => p[0] === 'w' && p !== 'w 0').sort((a, b) => m.weights[b][k] - m.weights[a][k]).filter(p => m.weights[p][k] > 0).slice(0, 2).map(p => p.slice(2)); return { desk: k, sure: e[k] / e.reduce((a, b) => a + b, 0), why }
}
