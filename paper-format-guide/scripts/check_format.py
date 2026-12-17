#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验文档是否符合实验报告 / 毕业论文模板版式规范。"""
import argparse
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
M = '{http://schemas.openxmlformats.org/officeDocument/2006/math}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'


def wt(tag):
    return W + tag


def text_of(el):
    return ''.join((t.text or '') for t in el.iter(wt('t')))


def val(el, attr='val', default=None):
    if el is None:
        return default
    v = el.get(wt(attr))
    return default if v is None else v


def child(el, tag):
    return None if el is None else el.find(wt(tag))


def style_by_id(styles_root, sid):
    for st in styles_root.findall(wt('style')):
        if st.get(wt('styleId')) == sid:
            return st
    return None


def has_on(el, tag):
    c = child(el, tag)
    if c is None:
        return False
    v = val(c)
    return v not in ('0', 'false', 'off')


def para_style(p):
    ps = p.find(wt('pPr') + '/' + wt('pStyle'))
    return val(ps) if ps is not None else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('docx')
    ap.add_argument('--kind', choices=['report', 'thesis'], required=True)
    args = ap.parse_args()

    results = []

    def check(ok, label, detail=''):
        results.append((bool(ok), label, detail))

    try:
        z = zipfile.ZipFile(args.docx)
    except Exception as e:
        print('FAIL 无法打开 docx:', e)
        return 2

    check(z.testzip() is None, 'zip 包完整')
    names = set(z.namelist())
    for part in ('word/document.xml', 'word/styles.xml', 'word/numbering.xml', 'word/settings.xml'):
        check(part in names, '存在部件 ' + part)

    doc = ET.fromstring(z.read('word/document.xml'))
    styles = ET.fromstring(z.read('word/styles.xml'))
    numbering = ET.fromstring(z.read('word/numbering.xml'))
    settings = ET.fromstring(z.read('word/settings.xml'))
    rels = {}
    if 'word/_rels/document.xml.rels' in names:
        rr = ET.fromstring(z.read('word/_rels/document.xml.rels'))
        rels = {r.get('Id'): r.get('Target') for r in rr}
    body = doc.find(wt('body'))

    # ---------- 样式检查 ----------
    def get_style_spacing(sid):
        st = style_by_id(styles, sid)
        return child(child(st, 'pPr'), 'spacing')

    def get_style_ppr(sid):
        return child(style_by_id(styles, sid), 'pPr')

    def get_style_rpr(sid):
        return child(style_by_id(styles, sid), 'rPr')

    a2 = style_by_id(styles, 'a2')
    check(a2 is not None, '存在 Normal 样式 a2')
    if a2 is not None:
        sp = child(child(a2, 'pPr'), 'spacing')
        ind = child(child(a2, 'pPr'), 'ind')
        jc = child(child(a2, 'pPr'), 'jc')
        sz = child(child(a2, 'rPr'), 'sz')
        check(val(sp, 'line') == '400' and val(sp, 'lineRule') == 'exact', 'Normal 行距为固定值 20 磅（line=400 exact）')
        check(val(ind, 'firstLineChars') == '200', 'Normal 首行缩进 2 字符')
        check(val(jc) == 'both', 'Normal 两端对齐')
        check(val(sz) == '24', 'Normal 字号小四 12 pt')

    expected_headings = {
        '1': {'before': '240', 'after': '120', 'ilvl': '0', 'sz': '32', 'lvl': '%1', 'outline': '0'},
        '21': {'before': '120', 'after': '120', 'ilvl': '1', 'sz': '28', 'lvl': '%1.%2', 'outline': '1'},
        '31': {'before': '120', 'after': '60', 'ilvl': '2', 'sz': '24', 'lvl': '%1.%2.%3', 'outline': '2'},
    }
    for sid, exp in expected_headings.items():
        st = style_by_id(styles, sid)
        check(st is not None, '存在标题样式 ' + sid)
        if st is None:
            continue
        ppr = child(st, 'pPr')
        rpr = child(st, 'rPr')
        sp = child(ppr, 'spacing')
        rf = child(rpr, 'rFonts')
        sz = child(rpr, 'sz')
        numpr = child(ppr, 'numPr')
        check(val(sp, 'before') == exp['before'] and val(sp, 'after') == exp['after']
              and val(sp, 'line') == '240' and val(sp, 'lineRule') == 'auto',
              '标题 %s 段前段后与单倍行距' % sid)
        check(val(rf, 'eastAsia') == '黑体' and has_on(rpr, 'b'), '标题 %s 黑体加粗' % sid)
        check(val(sz) == exp['sz'], '标题 %s 字号 %s 半磅' % (sid, exp['sz']))
        check(numpr is not None and val(child(numpr, 'numId')) == '12'
              and val(child(numpr, 'ilvl')) == exp['ilvl'], '标题 %s 绑定 numId=12 ilvl=%s' % (sid, exp['ilvl']))
        check(val(child(ppr, 'outlineLvl')) == exp['outline'], '标题 %s 大纲级别' % sid)
        if sid == '1':
            check(child(ppr, 'pageBreakBefore') is None, '一级标题不设段前分页')

    # 文前标题
    fh = style_by_id(styles, 'frontheading')
    check(fh is not None, '存在“文前标题”样式 frontheading')
    if fh is not None:
        rpr = child(fh, 'rPr')
        ppr = child(fh, 'pPr')
        rf = child(rpr, 'rFonts')
        check(val(child(rpr, 'sz')) == '32' and val(rf, 'eastAsia') == '黑体' and has_on(rpr, 'b'),
              '文前标题：黑体三号加粗')
        check(val(child(ppr, 'jc')) == 'center', '文前标题居中')

    # 图表注释
    note = style_by_id(styles, 'note')
    check(note is not None, '存在“图表注释”样式 note')
    if note is not None:
        rpr = child(note, 'rPr')
        ppr = child(note, 'pPr')
        rf = child(rpr, 'rFonts')
        check(val(child(rpr, 'sz')) == '18' and val(rf, 'eastAsia') == '宋体',
              '图表注释：宋体小五 9 pt')
        check(val(child(ppr, 'jc')) == 'left', '图表注释左对齐')

    # 代码样式
    code = style_by_id(styles, 'afff2')
    check(code is not None, '存在“代码”样式 afff2')
    if code is not None:
        ppr = child(code, 'pPr')
        rpr = child(code, 'rPr')
        rf = child(rpr, 'rFonts')
        check(val(rf, 'ascii') == 'Courier New' and val(rf, 'hAnsi') == 'Courier New'
              and val(rf, 'eastAsia') == '宋体', '代码字体：Courier New + 宋体')
        check(val(child(rpr, 'sz')) == '21', '代码字号五号 10.5 pt')
        check(child(ppr, 'pBdr') is not None and child(ppr, 'shd') is not None, '代码块有边框与底纹')
        check(val(child(ppr, 'shd'), 'fill') == 'F2F2F2', '代码底纹 F2F2F2')
        check(has_on(ppr, 'keepNext'), '代码块行 keepNext')
        check(has_on(ppr, 'keepLines'), '代码样式段中不分页 keepLines')
        ind = child(ppr, 'ind')
        check(val(ind, 'firstLine') == '0' or val(ind, 'firstLineChars') == '0', '代码无首行缩进')

    # 题注样式
    cap = style_by_id(styles, 'afd')
    check(cap is not None, '存在题注样式 afd')
    if cap is not None:
        rpr = child(cap, 'rPr')
        ppr = child(cap, 'pPr')
        rf = child(rpr, 'rFonts')
        check(val(child(rpr, 'sz')) == '18' and val(rf, 'eastAsia') == '宋体', '题注：宋体小五 9 pt')
        check(not has_on(rpr, 'b'), '题注不加粗')
        check(has_on(ppr, 'keepNext'), '题注 keepNext')

    figp = style_by_id(styles, 'afff1')
    check(figp is not None and has_on(child(figp, 'pPr'), 'keepNext'), '图片段落样式 keepNext')

    ad = style_by_id(styles, 'ad')
    check(ad is not None and val(child(child(ad, 'pPr'), 'spacing'), 'line') == '240',
          '表内文字样式 ad 单倍行距')

    # 编号
    num12 = None
    for n in numbering.findall(wt('num')):
        if n.get(wt('numId')) == '12':
            num12 = n
    check(num12 is not None, '存在 numId=12 的标题列表')
    if num12 is not None:
        aid = val(child(num12, 'abstractNumId'))
        absn = None
        for a in numbering.findall(wt('abstractNum')):
            if a.get(wt('abstractNumId')) == aid:
                absn = a
                break
        check(absn is not None, 'numId=12 指向有效 abstractNum')
        if absn is not None:
            lvls = absn.findall(wt('lvl'))
            mapping = {}
            for lv in lvls:
                mapping[val(child(lv, 'pStyle'))] = val(child(lv, 'lvlText'))
            check(mapping.get('1') == '%1' and mapping.get('21') == '%1.%2' and mapping.get('31') == '%1.%2.%3',
                  '标题多级编号文本 %1 / %1.%2 / %1.%2.%3')

    # ---------- 分节 ----------
    sects = list(body.iter(wt('sectPr')))
    cover_count = 1 if args.kind == 'report' else 2
    expect_sections = 4 if args.kind == 'report' else 8
    check(len(sects) == expect_sections, '分节数量为 %d（实际 %d）' % (expect_sections, len(sects)))

    def margin_check(s, top, right, bottom, left, header, footer):
        pm = child(s, 'pgMar')
        return (val(pm, 'top') == top and val(pm, 'right') == right and val(pm, 'bottom') == bottom
                and val(pm, 'left') == left and val(pm, 'header') == header
                and val(pm, 'footer') == footer and val(pm, 'gutter') == '0')

    if sects:
        check(margin_check(sects[0], '1871', '1474', '1361', '1588', '1361', '1247'), '封面页边距保持原设计')
        ok_margin = True
        for s in sects[cover_count:]:
            if not margin_check(s, '1418', '1418', '1418', '1701', '851', '992'):
                ok_margin = False
        check(ok_margin, '非封面各节页边距 2.5/2.5/3.0/2.5 cm，页眉 1.5、页脚 1.75 cm')
        check(all(child(s, 'titlePg') is None for s in sects), '各节均未启用“首页不同”')

    # 页眉有效文本
    def resolve(target):
        t = target.lstrip('/')
        return t if t.startswith('word/') else 'word/' + t

    def header_text(s, prev):
        for ref in s.findall(wt('headerReference')):
            if (ref.get(wt('type')) or 'default') == 'default':
                rid = ref.get(R + 'id')
                tgt = rels.get(rid)
                if tgt:
                    h = ET.fromstring(z.read(resolve(tgt)))
                    return text_of(h).strip()
        return prev

    eff = []
    cur = ''
    for s in sects:
        cur = header_text(s, cur)
        eff.append(cur)
    if args.kind == 'report':
        exp_h = ['', '摘要', '目录', '【实验题目占位符】实验报告']
    else:
        exp_h = ['', '', '摘要', 'Abstract', '目录', '内蒙古大学毕业论文',
                 '内蒙古大学毕业论文', '内蒙古大学毕业论文']
    check(eff == exp_h, '各节页眉文本顺序正确', '实际：' + str(eff))

    # 页码格式
    if args.kind == 'report' and len(sects) >= 4:
        cn, tocn, body_s = sects[1], sects[2], sects[3]
        check(val(child(cn, 'pgNumType'), 'fmt') == 'lowerRoman' and val(child(cn, 'pgNumType'), 'start') == '1',
              '中文摘要页码小写罗马数字从 i 开始')
        check(val(child(tocn, 'pgNumType'), 'fmt') == 'lowerRoman', '目录页码延续小写罗马数字')
        check(val(child(body_s, 'pgNumType'), 'start') == '1', '正文页码重新从 1 开始')
    if args.kind == 'thesis' and len(sects) >= 6:
        cn, en, tocn, body_s = sects[2], sects[3], sects[4], sects[5]
        check(val(child(cn, 'pgNumType'), 'fmt') == 'lowerRoman' and val(child(cn, 'pgNumType'), 'start') == '1',
              '中文摘要页码小写罗马数字从 i 开始')
        check(val(child(en, 'pgNumType'), 'fmt') == 'lowerRoman', '英文摘要页码延续小写罗马数字')
        check(val(child(tocn, 'pgNumType'), 'fmt') == 'lowerRoman', '目录页码延续小写罗马数字')
        check(val(child(body_s, 'pgNumType'), 'start') == '1', '正文页码重新从 1 开始')

    # ---------- 文档内容 ----------
    paras = list(body.iter(wt('p')))

    def ppr_of(p):
        return p.find(wt('pPr'))

    # 前置标题
    front = [(text_of(p).strip(), para_style(p)) for p in paras if para_style(p) == 'frontheading']
    front_texts = [t for t, _ in front]
    check('摘  要' in front_texts and '目录' in front_texts, '摘要标题与目录标题使用 frontheading 样式')
    title_expected = '【实验题目】' if args.kind == 'report' else '【论文题目】'
    check(title_expected in front_texts, '摘要页题目使用 frontheading 样式')

    # 目录
    toc_ps = [p for p in paras if para_style(p) in ('TOC1', 'TOC2', 'TOC3')]
    check(len(toc_ps) > 0, '存在目录条目')
    if toc_ps:
        check(any('TOC \\o' in (t.text or '') for t in toc_ps[0].iter(wt('instrText'))),
              '目录为 TOC 域（1-3 级）')
        bad_style = []
        for p in toc_ps:
            for r in p.iter(wt('r')):
                rs = child(child(r, 'rPr'), 'rStyle')
                if rs is not None and val(rs) == 'aff3':
                    bad_style.append(1)
        check(not bad_style, '目录条目无 Hyperlink 字符样式')
        tabs = child(ppr_of(toc_ps[0]), 'tabs')
        has_tab = False
        for t in (tabs.findall(wt('tab')) if tabs is not None else []):
            if val(t, 'val') == 'right' and val(t, 'pos') == '8787':
                has_tab = True
        check(has_tab, '目录右对齐点线制表位 8787')

    # 标题不得手打序号
    manual_numbers = []
    for p in paras:
        if para_style(p) in ('1', '21', '31'):
            txt = text_of(p)
            if re.match(r'^\s*\d+(?:\.\d+)*\s+', txt):
                manual_numbers.append(txt[:20])
    check(not manual_numbers, '正文标题未手打序号')

    # 参考文献 / 致谢：毕业论文默认包含并取消编号；实验报告默认不包含
    if args.kind == 'thesis':
        for name in ('参考文献', '致谢'):
            found = False
            for p in paras:
                if re.sub(r'\s+', '', text_of(p)) == name and para_style(p) == '1':
                    found = True
                    np = child(child(ppr_of(p), 'numPr'), 'numId')
                    check(val(np) == '0', name + '标题取消自动编号（numId=0）')
                    jc = child(ppr_of(p), 'jc')
                    check(val(jc) == 'center', name + '标题居中')
            check(found, '存在' + name + '标题')
    else:
        absent = []
        for name in ('参考文献', '致谢'):
            for p in paras:
                if re.sub(r'\s+', '', text_of(p)) == name and para_style(p) == '1':
                    absent.append(name)
        check(not absent, '实验报告默认不含参考文献与致谢标题')
        has_en = any(text_of(p).strip() == 'Abstract' or text_of(p).strip().startswith('Keywords:') for p in paras)
        check(not has_en, '实验报告仅保留中文摘要，不含英文摘要与英文关键词')

    # 图 / 表 / 注释
    n_fig = sum(1 for p in paras if para_style(p) == 'afff1')
    n_note = sum(1 for p in paras if para_style(p) == 'note')
    n_cap = sum(1 for p in paras if para_style(p) == 'afd')
    check(n_fig >= 1, '存在图片段落（afff1）')
    check(n_note >= 2, '存在图表注释段落（note）')
    bad_note = [text_of(p)[:12] for p in paras if para_style(p) == 'note'
                and not (text_of(p).startswith('【图注占位】') or text_of(p).startswith('【表注占位】'))]
    check(not bad_note, '图表注释段落内容与样式匹配')
    check(n_cap >= 2, '存在图题 / 表题 / 代码题（afd）')

    # 代码段落
    code_ps = [p for p in paras if para_style(p) == 'afff2']
    check(len(code_ps) >= 1, '存在代码段落（afff2）')
    code_dirty = 0
    for p in code_ps:
        ppr = ppr_of(p)
        if child(ppr, 'ind') is not None or child(ppr, 'pBdr') is not None:
            code_dirty += 1
        for r in p.iter(wt('r')):
            if child(child(r, 'rPr'), 'rFonts') is not None:
                code_dirty += 1
    check(code_dirty == 0, '代码段落无直接缩进 / 边框 / 字体覆盖')

    # 代码块分页与留白
    def style_chain(sid):
        out, seen = [], set()
        while sid and sid not in seen:
            seen.add(sid)
            st = style_by_id(styles, sid)
            if st is None:
                break
            out.append(st)
            based = child(st, 'basedOn')
            sid = val(based) if based is not None else None
        return out

    def effective_on(p, tag):
        ppr = p.find(wt('pPr'))
        d = child(ppr, tag) if ppr is not None else None
        if d is not None:
            return val(d) not in ('0', 'false', 'off')
        for st in style_chain(para_style(p)):
            stppr = child(st, 'pPr')
            c = child(stppr, tag) if stppr is not None else None
            if c is not None:
                return val(c) not in ('0', 'false', 'off')
        return False

    body_blocks = [c for c in list(body) if c.tag in (wt('p'), wt('tbl'))]
    code_blocks, cur_blk = [], []
    for i, el in enumerate(body_blocks):
        if el.tag == wt('p') and para_style(el) == 'afff2':
            cur_blk.append((i, el))
        elif cur_blk:
            code_blocks.append(cur_blk)
            cur_blk = []
    if cur_blk:
        code_blocks.append(cur_blk)

    split_bad, title_bad, tail_bad = [], [], []
    for blk in code_blocks:
        lines = [p for _, p in blk]
        n = len(lines)
        start_i, last_i = blk[0][0], blk[-1][0]
        prev_el = body_blocks[start_i - 1] if start_i > 0 else None
        prev_is_title = (prev_el is not None and prev_el.tag == wt('p')
                         and para_style(prev_el) == 'afd'
                         and re.match(r'^代码\s*\d+-\d+', text_of(prev_el).strip()))
        if prev_is_title and not effective_on(prev_el, 'keepNext'):
            title_bad.append(text_of(prev_el).strip()[:14])
        if any(not effective_on(p, 'keepNext') for p in lines):
            split_bad.append('%d 行' % n)
        nxt = body_blocks[last_i + 1] if last_i + 1 < len(body_blocks) else None
        if nxt is None:
            tail_bad.append('代码块位于文末')
        elif nxt.tag != wt('p'):
            tail_bad.append('代码块后紧接表格')
        elif para_style(nxt) == '1' and re.match(r'^\d+\s', text_of(nxt).strip()):
            tail_bad.append('代码块后直接紧接章标题')
        elif not text_of(nxt).strip():
            tail_bad.append('代码块后为空段')

    check(len(code_blocks) >= 1, '存在代码块（连续 afff2 段落）')
    check(not split_bad, '代码块每行有效 keepNext，整块同页不拆分', '异常：' + '、'.join(split_bad[:5]))

    codesplit_bad, codebr_bad = [], []
    for blk in code_blocks:
        for _, cp in blk:
            if not effective_on(cp, 'keepLines'):
                codesplit_bad.append('%d 行' % len(blk))
                break
        for _, cp in blk:
            if list(cp.iter(wt('br'))) and any(x.get(wt('type')) in (None, 'textWrapping') for x in cp.iter(wt('br'))):
                codebr_bad.append(text_of(cp).strip()[:20] or '空段')
    check(not codesplit_bad, '代码段落有效 keepLines，段内不被分页切开', '异常：' + '、'.join(codesplit_bad[:3]))
    check(not codebr_bad, '代码段内无软换行（每行独立成段）', '异常：' + '；'.join(codebr_bad[:3]))
    check(not title_bad, '代码题有效 keepNext 与代码块同页', '异常：' + '、'.join(title_bad[:3]))
    check(not tail_bad, '代码块后接代码说明或正文，不直接紧接章标题', '异常：' + '；'.join(tail_bad[:3]))

    manual_code = []
    for p in paras:
        if para_style(p) == 'afff2':
            continue
        ppr = ppr_of(p)
        if child(ppr, 'pBdr') is not None and child(ppr, 'shd') is not None:
            manual_code.append(text_of(p).strip()[:14] or '空段')
    check(not manual_code, '代码块均套用 afff2 样式，无手动边框与底纹段落',
          '疑似：' + '；'.join(manual_code[:3]))

    # 列表：禁用圆点项目符号，改用编号段落
    bullet_num_ids = set()
    for an in numbering.findall(wt('abstractNum')):
        for lvl in an.findall(wt('lvl')):
            nf = child(lvl, 'numFmt')
            if val(nf) == 'bullet':
                bullet_num_ids.add(val(child(lvl, 'pStyle')))
    bullet_numids = set()
    for nm in numbering.findall(wt('num')):
        an_ref = child(nm, 'abstractNumId')
        for an in numbering.findall(wt('abstractNum')):
            if val(an, 'abstractNumId') == val(an_ref):
                if any(val(child(l, 'numFmt')) == 'bullet' for l in an.findall(wt('lvl'))):
                    bullet_numids.add(val(nm, 'numId'))
    bullet_styles = set(x for x in bullet_num_ids if x)

    bullet_ps, bullet_manual = [], []
    for p in paras:
        if para_style(p) in bullet_styles:
            bullet_ps.append(text_of(p).strip()[:16] or '空段')
            continue
        ppr_b = ppr_of(p)
        numpr_b = child(ppr_b, 'numPr')
        if numpr_b is not None and val(child(numpr_b, 'numId')) in bullet_numids:
            bullet_ps.append(text_of(p).strip()[:16] or '空段')
            continue
        t = text_of(p).strip()
        if t.startswith(('•', '·', '●', '▪', '◦')):
            bullet_manual.append(t[:16])
    check(not bullet_ps, '未使用圆点项目符号列表（样式或 bullet 自动编号）', '异常：' + '；'.join(bullet_ps[:3]))
    check(not bullet_manual, '段首未手打圆点项目符号', '异常：' + '；'.join(bullet_manual[:3]))

    # 引用上标：单一文献、按出现顺序递增
    sup_runs = []
    for p in body.iter(wt('p')):
        for r in p.iter(wt('r')):
            va = child(child(r, 'rPr'), 'vertAlign')
            if val(va) == 'superscript':
                t = ''.join((x.text or '') for x in r.iter(wt('t'))).strip()
                sup_runs.append(t)
    if args.kind == 'thesis':
        check(len(sup_runs) >= 1, '存在正文引用上标（%d 处）' % len(sup_runs))
        bad = [t for t in sup_runs if not re.fullmatch(r'\[\d+\]', t)]
        check(not bad, '每个引用位置仅标注一个上标文献（格式 [n]）',
              '异常：' + '、'.join(bad[:5]))
        nums = []
        for t in sup_runs:
            m = re.fullmatch(r'\[(\d+)\]', t)
            if m:
                nums.append(int(m.group(1)))
        order_ok = all(nums[i] <= nums[i + 1] for i in range(len(nums) - 1))
        check(order_ok, '正文引用上标编号按出现顺序从小到大排列',
              '顺序为 %s；应重排文末参考文献顺序，不修改正文' % nums)
        ref_count = sum(1 for p in paras if para_style(p) == 'a1')
        check(bool(nums) and max(nums) <= ref_count,
              '引用编号不超出参考文献条目数量（%d 条）' % ref_count)
    else:
        check(len(sup_runs) == 0, '实验报告不含参考文献引用上标')

    # 关键词加粗
    kw_ok = True
    for p in paras:
        txt = text_of(p)
        label = ''
        if txt.startswith('关键词：'):
            label = '关键词：'
        elif txt.startswith('Keywords:'):
            label = 'Keywords:'
        if not label:
            continue
        has_bold = False
        for r in p.iter(wt('r')):
            if label in ''.join(t.text or '' for t in r.iter(wt('t'))) and has_on(child(r, 'rPr'), 'b'):
                has_bold = True
        if not has_bold:
            kw_ok = False
    check(kw_ok, '关键词 / Keywords 标签加粗')

    # 公式
    formula_ps = [p for p in paras if list(p.iter(M + 'oMath'))]
    check(len(formula_ps) >= 1, '存在 OMML 公式段落（%d 个）' % len(formula_ps))
    formula_ok = True
    for p in formula_ps:
        tabs = child(ppr_of(p), 'tabs')
        pos = {}
        for t in (tabs.findall(wt('tab')) if tabs is not None else []):
            pos[val(t, 'val')] = val(t, 'pos')
        if pos.get('center') != '4394' or pos.get('right') != '8787':
            formula_ok = False
    check(formula_ok, '公式段制表位居中 4394 / 右对齐 8787')

    # 表格
    tables = list(body.iter(wt('tbl')))
    check(len(tables) >= 1, '存在表格（%d 张）' % len(tables))
    table_ok = {'grid': True, 'header': True, 'split': True, 'sz': True, 'layout': True, 'allow_split': True}
    for tbl in tables:
        grid = [int(g.get(wt('w'))) for g in tbl.findall(wt('tblGrid') + '/' + wt('gridCol'))]
        if sum(grid) != 8787 or grid != [940, 1974, 2914, 2959]:
            table_ok['grid'] = False
        layout = child(child(tbl, 'tblPr'), 'tblLayout')
        if val(layout, 'type') != 'fixed':
            table_ok['layout'] = False
        trs = tbl.findall(wt('tr'))
        for i, tr in enumerate(trs):
            trpr = child(tr, 'trPr')
            if child(trpr, 'cantSplit') is None:
                table_ok['split'] = False
            if i == 0 and child(trpr, 'tblHeader') is None:
                table_ok['header'] = False
        for sz in tbl.iter(wt('sz')):
            if val(sz) != '21':
                table_ok['sz'] = False
        for sz in tbl.iter(wt('szCs')):
            if val(sz) != '21':
                table_ok['sz'] = False
        for p in tbl.iter(wt('p')):
            if child(child(p, 'pPr'), 'keepNext') is not None:
                table_ok['allow_split'] = False
    check(table_ok['grid'], '表格列宽合计 8787（940/1974/2914/2959）')
    check(table_ok['layout'], '表格固定布局 tblLayout=fixed')
    check(table_ok['header'], '表首行重复标题行 tblHeader')
    check(table_ok['split'], '表格行禁止跨页 cantSplit')
    check(table_ok['sz'], '表内文字五号（sz=21）')
    check(table_ok['allow_split'], '表格允许跨页：单元格段落不设 keepNext')

    # 正文引用占位（动态按实际对象校验）
    top_blocks = [c for c in list(body) if c.tag in (wt('p'), wt('tbl'))]
    top_ps = [c for c in top_blocks if c.tag == wt('p')]
    ref_ps = [p for p in top_ps if text_of(p).startswith('【正文引用占位】请在此处引用')]
    ref_texts = [text_of(p).strip() for p in ref_ps]
    obj_counts = {'图': 0, '表': 0, '式': 0, '代码': 0}
    missing_refs = []
    for i, b in enumerate(top_blocks):
        if b.tag != wt('p'):
            continue
        style = para_style(b)
        t = text_of(b).strip()
        prev = top_blocks[i - 1] if i > 0 and top_blocks[i - 1].tag == wt('p') else None
        prev_text = text_of(prev).strip() if prev is not None else ''
        kind = None
        num = None
        if style == 'afff1':
            nxt = top_blocks[i + 1] if i + 1 < len(top_blocks) and top_blocks[i + 1].tag == wt('p') else None
            m = re.match(r'^图\s*(\d+-\d+)', text_of(nxt).strip() if nxt is not None else '')
            kind = '图'
            num = m.group(1) if m else None
            expected = '【正文引用占位】请在此处引用图%s。' % num if num else None
        elif style == 'afd' and re.match(r'^表\s*(\d+-\d+)', t):
            kind = '表'
            num = re.match(r'^表\s*(\d+-\d+)', t).group(1)
            expected = '【正文引用占位】请在此处引用表%s。' % num
        elif style == 'afd' and re.match(r'^代码\s*(\d+-\d+)', t):
            kind = '代码'
            num = re.match(r'^代码\s*(\d+-\d+)', t).group(1)
            expected = '【正文引用占位】请在此处引用代码%s。' % num
        elif list(b.iter(M + 'oMath')):
            m = re.search(r'（\s*(\d+-\d+)\s*）', t)
            kind = '式'
            num = m.group(1) if m else None
            expected = '【正文引用占位】请在此处引用式（%s）。' % num if num else None
        if kind:
            obj_counts[kind] += 1
            if expected is None or prev_text != expected:
                missing_refs.append('%s%s（前文：%s）' % (kind, num or '?', prev_text[:24] or '无'))

    ref_fig = [t for t in ref_texts if re.fullmatch(r'【正文引用占位】请在此处引用图\d+-\d+。', t)]
    ref_tab = [t for t in ref_texts if re.fullmatch(r'【正文引用占位】请在此处引用表\d+-\d+。', t)]
    ref_for = [t for t in ref_texts if re.fullmatch(r'【正文引用占位】请在此处引用式（\d+-\d+）。', t)]
    ref_code = [t for t in ref_texts if re.fullmatch(r'【正文引用占位】请在此处引用代码\d+-\d+。', t)]
    expected_total = sum(obj_counts.values())
    check(len(ref_ps) == expected_total,
          '正文引用占位数量与对象一致（对象 %d，占位 %d）' % (expected_total, len(ref_ps)))
    check(len(ref_fig) == obj_counts['图'], '图对象与正文引用占位一一对应（%d / %d）' % (obj_counts['图'], len(ref_fig)))
    check(len(ref_tab) == obj_counts['表'], '表对象与正文引用占位一一对应（%d / %d）' % (obj_counts['表'], len(ref_tab)))
    check(len(ref_for) == obj_counts['式'], '公式对象与正文引用占位一一对应（%d / %d）' % (obj_counts['式'], len(ref_for)))
    check(len(ref_code) == obj_counts['代码'], '代码对象与正文引用占位一一对应（%d / %d）' % (obj_counts['代码'], len(ref_code)))
    check(not missing_refs, '每个对象紧邻上方均有编号匹配的正文引用占位',
          '缺失或编号不符：' + '；'.join(missing_refs[:3]))
    ref_fmt_ok = True
    for p in ref_ps:
        ppr = ppr_of(p)
        if para_style(p) not in (None, 'a2'):
            ref_fmt_ok = False
        ind = child(ppr, 'ind')
        if val(ind, 'firstLine') != '480' and val(ind, 'firstLineChars') != '200':
            ref_fmt_ok = False
    check(ref_fmt_ok, '正文引用占位段落使用正文样式与 2 字符首行缩进')

    # settings
    uf = settings.find(wt('updateFields'))
    check(uf is not None and val(uf) in ('true', '1'), '打开时更新域 updateFields=true')

    # ---------- 输出 ----------
    passed = sum(1 for ok, _, _ in results if ok)
    print('校验对象：%s' % args.docx)
    print('文档类型：%s' % ('实验报告' if args.kind == 'report' else '毕业论文'))
    for ok, label, detail in results:
        mark = 'PASS' if ok else 'FAIL'
        line = '%-4s %s' % (mark, label)
        if not ok and detail:
            line += '  [' + detail + ']'
        print(line)
    print('结果：%d / %d 项通过' % (passed, len(results)))
    return 0 if passed == len(results) else 1


if __name__ == '__main__':
    sys.exit(main())
