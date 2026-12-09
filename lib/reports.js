/* PRs One reports – one description of a list turns into an A4 PDF (font: PV Gothic, a Century Gothic look-alike)
   or an Excel file (font: Century Gothic) set up to print on A4. Portrait when the columns fit, landscape when they do not;
   very wide lists (a month register) are shrunk to the page width. Used by PV Schools and PV Girls Home. */
(function () {
  const V = '5';
  const base = new URL('.', document.currentScript.src).href;
  const loaded = {};
  const load = f => loaded[f] || (loaded[f] = new Promise((ok, no) => {
    const s = document.createElement('script'); s.src = base + f + '?v=' + V;
    s.onload = ok; s.onerror = () => { delete loaded[f]; no(new Error('Could not load the report tools. Check the internet and try again.')); };
    document.head.appendChild(s);
  }));

  const GREEN = [15, 77, 47], GOLD = [226, 174, 63], INK = [34, 34, 34], MUTE = [110, 110, 110], LINE = [214, 196, 150], ALT = [251, 247, 237];
  const COL = {red: [176, 32, 32], green: [21, 115, 60], amber: [158, 98, 0], blue: [26, 62, 140], grey: [125, 125, 125]};
  const FILL = {red: [253, 230, 230], green: [225, 243, 230], amber: [255, 238, 200], blue: [226, 235, 252], grey: [232, 232, 232], cream: [248, 241, 227]};
  const hex = c => c.map(v => v.toString(16).padStart(2, '0')).join('').toUpperCase();
  const M = 12, USE = {p: 210 - 2 * M, l: 297 - 2 * M};

  const val = c => c != null && typeof c === 'object' && !Array.isArray(c) ? c.v : c;
  const txt = c => { const v = val(c); return v == null ? '' : String(v); };
  const printed = () => new Intl.DateTimeFormat('en-IN', {timeZone: 'Asia/Kolkata', day: 'numeric', month: 'short', year: 'numeric', hour: 'numeric', minute: '2-digit'}).format(new Date()).replace(/,/g, '').replace(/ (\d+:\d+)/, ', $1');
  const fileName = s => String(s).replace(/[–—]/g, '-').replace(/[\\/:*?"<>|]+/g, '-').replace(/\s+/g, ' ').trim();

  // portrait or landscape, and how much to shrink
  function layout(spec) {
    const wide = Math.max(...spec.sections.map(s => s.cols.reduce((a, c) => a + (c.w || 20), 0)));
    const o = spec.orient === 'p' || spec.orient === 'l' ? spec.orient : wide <= USE.p ? 'p' : 'l';
    return {o, wide, k: Math.min(1, USE[o] / wide)};
  }
  function save(blob, name) {
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; a.rel = 'noopener';
    document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 8000);
  }
  async function dataUrl(src) {
    try { const b = await (await fetch(src)).blob(); return await new Promise(ok => { const r = new FileReader(); r.onload = () => ok(r.result); r.readAsDataURL(b); }); } catch (e) { return null; }
  }

  async function pdf(spec) {
    await load('jspdf.umd.min.js'); await load('jspdf.plugin.autotable.min.js'); await load('report-fonts.js');
    const {jsPDF} = window.jspdf, L = layout(spec), when = printed();
    const doc = new jsPDF({orientation: L.o === 'l' ? 'landscape' : 'portrait', unit: 'mm', format: 'a4', compress: true});
    doc.addFileToVFS('pvg-r.ttf', window.PV_FONTS.regular); doc.addFont('pvg-r.ttf', 'PVG', 'normal');
    doc.addFileToVFS('pvg-b.ttf', window.PV_FONTS.bold); doc.addFont('pvg-b.ttf', 'PVG', 'bold');
    doc.setProperties({title: spec.title, subject: spec.place, author: spec.by || spec.place, creator: 'PRs One'});
    const W = doc.internal.pageSize.getWidth(), H = doc.internal.pageSize.getHeight();
    const logo = spec.logo ? await dataUrl(spec.logo) : null;
    const fs = Math.max(6, +(9 * Math.max(L.k, .66)).toFixed(1));
    const table = window.autoTable || ((d, o) => d.autoTable(o));

    // first page: title and the line under it
    let y = 33;
    doc.setFont('PVG', 'bold'); doc.setFontSize(15); doc.setTextColor(...INK);
    const tl = doc.splitTextToSize(spec.title, W - 2 * M); doc.text(tl, M, y); y += tl.length * 6;
    if (spec.sub) { doc.setFont('PVG', 'normal'); doc.setFontSize(9.5); doc.setTextColor(...MUTE); const sl = doc.splitTextToSize(spec.sub, W - 2 * M); doc.text(sl, M, y); y += sl.length * 4.4; }
    y += 2;

    for (const sec of spec.sections) {
      const sum = sec.cols.reduce((a, c) => a + (c.w || 20), 0), stretch = Math.max(L.k, sum < USE[L.o] ? USE[L.o] / sum : L.k);
      const widths = sec.cols.map(c => (c.w || 20) * (sec.fill === false ? L.k : stretch));
      if (sec.heading) {
        if (y > H - 40) { doc.addPage(); y = 32; }
        doc.setFont('PVG', 'bold'); doc.setFontSize(11); doc.setTextColor(...GREEN); doc.text(sec.heading, M, y + 4); y += 7;
      }
      table(doc, {
        startY: y, margin: {left: M, right: M, top: 30, bottom: 17},
        head: [sec.cols.map(c => c.h)], body: sec.rows.map(r => r.map(txt)), foot: sec.foot ? [sec.foot.map(txt)] : undefined,
        theme: 'grid', showHead: 'everyPage', showFoot: 'lastPage', rowPageBreak: 'avoid', tableWidth: widths.reduce((a, b) => a + b, 0),
        styles: {font: 'PVG', fontSize: fs, cellPadding: {top: 1.4, bottom: 1.4, left: 1.6, right: 1.6}, lineColor: LINE, lineWidth: .15, textColor: INK, valign: 'middle', overflow: 'linebreak'},
        headStyles: {font: 'PVG', fontStyle: 'bold', fillColor: GREEN, textColor: 255, halign: 'center', fontSize: fs},
        footStyles: {font: 'PVG', fontStyle: 'bold', fillColor: FILL.cream, textColor: INK},
        alternateRowStyles: {fillColor: ALT},
        columnStyles: Object.fromEntries(sec.cols.map((c, i) => [i, {cellWidth: widths[i], halign: c.a === 'c' ? 'center' : c.a === 'r' ? 'right' : 'left'}])),
        didParseCell: d => {
          const cw = widths[d.column.index];
          if (cw < 12.5) { d.cell.styles.cellPadding = {top: 1.2, bottom: 1.2, left: cw < 8 ? .3 : .6, right: cw < 8 ? .3 : .6}; if (d.section === 'head') d.cell.styles.fontSize = Math.min(fs, cw < 8 ? 6.3 : 7); }
          if (d.section === 'foot') d.cell.styles.halign = (sec.cols[d.column.index] || {}).a === 'c' ? 'center' : (sec.cols[d.column.index] || {}).a === 'r' ? 'right' : 'left';
          if (d.section !== 'body') return;
          const raw = sec.rows[d.row.index][d.column.index];
          if ((sec.bold || []).includes(d.row.index)) d.cell.styles.fontStyle = 'bold';
          if (raw && typeof raw === 'object') {
            if (raw.c) d.cell.styles.textColor = COL[raw.c]; if (raw.f) d.cell.styles.fillColor = FILL[raw.f]; if (raw.b) d.cell.styles.fontStyle = 'bold';
          }
        }
      });
      y = doc.lastAutoTable.finalY + 6;
    }
    if (spec.notes && spec.notes.length) {
      doc.setFont('PVG', 'normal'); doc.setFontSize(8); doc.setTextColor(...MUTE);
      for (const n of spec.notes) { const nl = doc.splitTextToSize(n, W - 2 * M); if (y + nl.length * 3.6 > H - 18) { doc.addPage(); y = 32; } doc.text(nl, M, y); y += nl.length * 3.6 + 1; }
    }
    // every page: header with the logo, footer with page numbers
    const n = doc.internal.getNumberOfPages();
    for (let i = 1; i <= n; i++) {
      doc.setPage(i);
      if (logo) { try { doc.addImage(logo, 'PNG', M, 8, 13, 13); } catch (e) {} }
      const x = logo ? M + 16 : M;
      doc.setFont('PVG', 'bold'); doc.setFontSize(12.5); doc.setTextColor(...GREEN); doc.text(spec.place || '', x, 13.5);
      doc.setFont('PVG', 'normal'); doc.setFontSize(8); doc.setTextColor(...MUTE); if (spec.tag) doc.text(spec.tag, x, 18);
      doc.text('Printed ' + when + (spec.by ? ' · ' + spec.by : ''), W - M, 13.5, {align: 'right'});
      if (i > 1) { doc.setFont('PVG', 'bold'); doc.setTextColor(...INK); doc.text(doc.splitTextToSize(spec.title, W / 2)[0], W - M, 18, {align: 'right'}); }
      doc.setDrawColor(...GOLD); doc.setLineWidth(.6); doc.line(M, 23, W - M, 23);
      doc.setLineWidth(.3); doc.line(M, H - 12, W - M, H - 12);
      doc.setFont('PVG', 'normal'); doc.setFontSize(7.5); doc.setTextColor(...MUTE);
      doc.text(`${spec.place || ''} · ${spec.title}`.slice(0, 110), M, H - 7.5);
      doc.text(`Page ${i} of ${n}`, W - M, H - 7.5, {align: 'right'});
    }
    const blob = doc.output('blob'), name = fileName(spec.file || spec.title) + '.pdf';
    // spec.share: hand the PDF to the phone's share sheet (WhatsApp…) when it can take files; else download as before
    if (spec.share && navigator.canShare) {
      try { const file = new File([blob], name, {type: 'application/pdf'});
        if (navigator.canShare({files: [file]})) { await navigator.share({files: [file], title: spec.title, text: spec.shareText || spec.title}); return 'shared'; } }
      catch (e) { if (e && e.name === 'AbortError') return 'cancelled'; }
    }
    save(blob, name); return 'saved';
  }

  async function xlsx(spec) {
    await load('exceljs.min.js');
    const when = printed(), F = 'Century Gothic';
    const wb = new window.ExcelJS.Workbook(); wb.creator = spec.by || 'PRs One'; wb.created = new Date();
    const font = (o = {}) => ({name: F, size: o.size || 10, bold: !!o.bold, italic: !!o.italic, color: {argb: 'FF' + hex(o.color || INK)}});
    const border = {style: 'thin', color: {argb: 'FF' + hex(LINE)}};
    const box = {top: border, left: border, bottom: border, right: border};
    const used = new Set();
    const sheetName = n => { let b = fileName(n || 'Report').replace(/[\[\]:*?/\\']/g, '').slice(0, 28) || 'Report', x = b, i = 2; while (used.has(x.toLowerCase())) x = b.slice(0, 26) + ' ' + i++; used.add(x.toLowerCase()); return x; };
    // one sheet per table, so every table keeps its own column widths and its own A4 page setup
    spec.sections.forEach((sec, si) => {
      const wide = sec.cols.reduce((a, c) => a + (c.w || 20), 0);
      const o = si === 0 && (spec.orient === 'p' || spec.orient === 'l') ? spec.orient : wide <= USE.p ? 'p' : 'l';
      const ws = wb.addWorksheet(sheetName(sec.sheet || (si === 0 ? spec.sheet || spec.title.split(' – ')[0] : sec.heading)), {
        properties: {defaultRowHeight: 17}, views: [{showGridLines: false}],
        pageSetup: {paperSize: 9, orientation: o === 'l' ? 'landscape' : 'portrait', fitToPage: true, fitToWidth: 1, fitToHeight: 0, horizontalCentered: true,
          margins: {left: .45, right: .45, top: .65, bottom: .6, header: .25, footer: .25}}
      });
      ws.headerFooter.oddHeader = `&L&"${F},Bold"&10${(spec.place || '').replace(/&/g, '&&')}&R&"${F},Regular"&8Printed ${when}`;
      ws.headerFooter.oddFooter = `&L&"${F},Regular"&8${(spec.title || '').replace(/&/g, '&&')}&R&"${F},Regular"&8Page &P of &N`;
      const n = sec.cols.length;
      sec.cols.forEach((c, i) => { ws.getColumn(i + 1).width = Math.max(4.5, Math.min(60, (c.w || 20) * .53 + 1)); });
      const merged = (r, text, f, h) => { const row = ws.getRow(r); row.getCell(1).value = text; row.getCell(1).font = f; row.getCell(1).alignment = {vertical: 'middle', wrapText: false}; if (h) row.height = h; if (n > 1) ws.mergeCells(r, 1, r, n); };
      let r = 1;
      merged(r++, spec.place || '', font({size: 14, bold: true, color: GREEN}), 22);
      merged(r++, spec.title, font({size: 12, bold: true}), 19);
      if (spec.sub) merged(r++, spec.sub, font({size: 9, color: MUTE}));
      merged(r++, 'Printed ' + when + (spec.by ? ' · ' + spec.by : ''), font({size: 8, color: MUTE}));
      r++;
      if (sec.heading) { merged(r++, sec.heading, font({size: 11, bold: true, color: GREEN}), 19); }
      const head = r, hr = ws.getRow(r++);
      sec.cols.forEach((c, i) => { const cell = hr.getCell(i + 1); cell.value = c.h; cell.font = font({bold: true, color: [255, 255, 255], size: (c.w || 20) < 8 ? 8 : 10});
        cell.fill = {type: 'pattern', pattern: 'solid', fgColor: {argb: 'FF' + hex(GREEN)}}; cell.alignment = {horizontal: 'center', vertical: 'middle', wrapText: true}; cell.border = box; });
      hr.height = sec.cols.some(c => /\n/.test(c.h)) ? 30 : 20;
      const put = (vals, isFoot, idx) => {
        const row = ws.getRow(r++);
        sec.cols.forEach((c, i) => {
          const raw = vals[i], v = val(raw), cell = row.getCell(i + 1);
          cell.value = v == null || v === '' ? null : typeof v === 'number' ? v : (/^-?\d+(\.\d+)?$/.test(String(v)) && c.num !== false ? +v : String(v));
          const o2 = raw && typeof raw === 'object' ? raw : {};
          cell.font = font({bold: isFoot || o2.b || (sec.bold || []).includes(idx), color: o2.c ? COL[o2.c] : INK, size: (c.w || 20) < 8 ? 9 : 10});
          const fill = o2.f ? FILL[o2.f] : isFoot ? FILL.cream : idx % 2 ? ALT : null;
          if (fill) cell.fill = {type: 'pattern', pattern: 'solid', fgColor: {argb: 'FF' + hex(fill)}};
          cell.alignment = {horizontal: c.a === 'c' ? 'center' : c.a === 'r' ? 'right' : 'left', vertical: 'middle', wrapText: true};
          cell.border = box;
        });
      };
      sec.rows.forEach((row, i) => put(row, false, i));
      if (sec.foot) put(sec.foot, true, -1);
      r++;
      for (const note of spec.notes || []) { const row = ws.getRow(r++); row.getCell(1).value = note; row.getCell(1).font = font({size: 8, color: MUTE}); }
      ws.pageSetup.printTitlesRow = `${head}:${head}`;
      ws.views = [{state: 'frozen', ySplit: head, showGridLines: false}];
    });
    const buf = await wb.xlsx.writeBuffer();
    save(new Blob([buf], {type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'}), fileName(spec.file || spec.title) + '.xlsx');
  }

  window.PVReport = {pdf, xlsx};
})();
