// Emulator Apps Script minimal (read-only snapshot) untuk menjalankan Code.gs di Node.
// Jalankan dengan TZ=Asia/Jakarta.
const fs = require('fs');
const vm = require('vm');

function revive(v) {
  if (v && typeof v === 'object') {
    if (v.__d) return new Date(v.__d.length <= 10 ? v.__d + 'T00:00:00' : v.__d);
    if (v.__t) return new Date('1899-12-30T' + v.__t);
  }
  return v;
}

function makeSS(snapPath) {
  const snap = JSON.parse(fs.readFileSync(snapPath, 'utf8'));
  const sheets = {};
  const chain = (target) => new Proxy(target, {
    get(t, p) { if (p in t) return t[p]; if (typeof p === 'symbol') return undefined; return () => chain({}); }
  });
  function makeSheet(name, rows, maxCols) {
    const data = rows.map(r => r.map(revive));
    const sh = {
      _data: data,
      getName: () => name,
      getLastRow: () => { let n = data.length; while (n > 0 && data[n - 1].every(c => c === '' || c === null)) n--; return n; },
      getLastColumn: () => data.reduce((m, r) => { let n = r.length; while (n > 0 && (r[n - 1] === '' || r[n - 1] === null)) n--; return Math.max(m, n); }, 0),
      getMaxRows: () => Math.max(data.length, 1000),
      getMaxColumns: () => Math.max(maxCols || 0, data.reduce((m, r) => Math.max(m, r.length), 0), 1),
      getRange(a, b, c, d) {
        let r, col, nr = 1, nc = 1;
        if (typeof a === 'string') {
          const m = a.replace(/^.*!/, '').match(/^([A-Z]+)(\d+)?(?::([A-Z]+)(\d+)?)?$/);
          const cn = s => s.split('').reduce((x, ch) => x * 26 + ch.charCodeAt(0) - 64, 0);
          col = cn(m[1]); r = m[2] ? +m[2] : 1;
          const c2 = m[3] ? cn(m[3]) : col, r2 = m[4] ? +m[4] : (m[2] ? r : sh.getLastRow());
          nr = r2 - r + 1; nc = c2 - col + 1;
        } else { r = a; col = b; nr = c || 1; nc = d || 1; }
        return makeRange(sh, r, col, nr, nc);
      },
      getDataRange() { return makeRange(sh, 1, 1, Math.max(sh.getLastRow(), 1), Math.max(sh.getLastColumn(), 1)); },
      insertColumnsAfter() { return sh; }, insertColumnBefore() { return sh; }, deleteRow() { return sh; },
      appendRow(v) { data.push(v.slice()); return sh; },
    };
    return chain(sh);
  }
  function makeRange(sh, r, c, nr, nc) {
    const data = sh._data;
    const rg = {
      getValues() {
        const out = [];
        for (let i = 0; i < nr; i++) { const row = data[r - 1 + i] || []; const o = []; for (let j = 0; j < nc; j++) { const v = row[c - 1 + j]; o.push(v === undefined || v === null ? '' : v); } out.push(o); }
        return out;
      },
      getDisplayValues() { return rg.getValues().map(rw => rw.map(v => v instanceof Date ? v.toISOString() : String(v))); },
      getValue() { return rg.getValues()[0][0]; },
      setValues(v) { v.forEach((row, i) => { while (data.length < r + i) data.push([]); const tr = data[r - 1 + i]; row.forEach((x, j) => { tr[c - 1 + j] = x; }); }); return chain(rg); },
      setValue(x) { return rg.setValues([[x]]); },
      getRow: () => r, getColumn: () => c, getNumRows: () => nr, getNumColumns: () => nc,
    };
    return chain(rg);
  }
  Object.keys(snap).forEach(n => { sheets[n] = makeSheet(n, snap[n].data, snap[n].maxCols); });
  const ss = chain({
    getSheetByName: n => sheets[n] || null,
    getSheets: () => Object.values(sheets),
    insertSheet: n => (sheets[n] = makeSheet(n, [], 26)),
    getId: () => 'snapshot',
  });
  return ss;
}

function pad(n, w) { return String(n).padStart(w || 2, '0'); }
function formatDate(d, tz, fmt) {
  d = new Date(d);
  const map = { yyyy: d.getFullYear(), MM: pad(d.getMonth() + 1), dd: pad(d.getDate()), HH: pad(d.getHours()), mm: pad(d.getMinutes()), ss: pad(d.getSeconds()) };
  return fmt.replace(/yyyy|MM|dd|HH|mm|ss/g, k => map[k]);
}

function load(codePath, snapPath, extra) {
  const ss = makeSS(snapPath);
  const cache = {};
  const ctx = {
    console, Math, JSON, Date, Number, String, Object, Array, RegExp, Set, Map, isNaN, parseFloat, parseInt, Error,
    SpreadsheetApp: { getActiveSpreadsheet: () => ss, openById: () => ss, flush() {}, newDataValidation: () => new Proxy({}, { get: (t, p) => () => ctx.SpreadsheetApp.newDataValidation() }) },
    Utilities: { formatDate, getUuid: () => 'uuid-' + Math.random().toString(36).slice(2), sleep() {} },
    Session: { getScriptTimeZone: () => 'Asia/Jakarta' },
    CacheService: { getScriptCache: () => ({ get: k => cache[k] || null, put: (k, v) => { cache[k] = v; }, remove: k => { delete cache[k]; }, getAll: ks => ({}), putAll() {}, removeAll() {} }) },
    LockService: { getScriptLock: () => ({ waitLock() {}, tryLock: () => true, releaseLock() {} }) },
    PropertiesService: { getScriptProperties: () => ({ getProperty: () => null, setProperty() {} }) },
    ContentService: { createTextOutput: s => ({ setMimeType() { return this; }, _s: s }), MimeType: { JSON: 'json' } },
  };
  vm.createContext(ctx);
  let code = fs.readFileSync(codePath, 'utf8');
  if (extra) code = extra(code);
  vm.runInContext(code, ctx, { filename: 'Code.gs' });
  return { ctx, ss };
}
module.exports = { load };
