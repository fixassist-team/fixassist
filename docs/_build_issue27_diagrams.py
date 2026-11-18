"""Build editable draw.io and matching SVG previews with Python stdlib (3.7+).

Run from any directory: python docs/_build_issue27_diagrams.py
Node IDs are referenced in process review; no application code is changed.
"""
from pathlib import Path
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
COL = 340
TOP = 180
COLORS = ['#eef6ff', '#f2fbf4', '#fff8eb', '#f7f1ff']


class Diagram:
    def __init__(self, name, title, roles, height, notes):
        self.name, self.title, self.roles = name, title, roles
        self.height, self.notes = height, notes
        self.nodes, self.edges = {}, []

    def node(self, key, lane, y, text, kind='task', x=None, bottleneck=False, width=None, height=None, font=14):
        w, h = (44, 44) if kind in ('start', 'end') else ((84, 84) if kind in ('xor','and') else (244, 72))
        w, h = width or w, height or h
        cx = 40 + lane * COL + COL / 2 if x is None else x
        self.nodes[key] = dict(lane=lane, x=cx-w/2, y=y, w=w, h=h, text=text, kind=kind, bottleneck=bottleneck, font=font)

    def anchor(self, key, side):
        n = self.nodes[key]
        return {'top': (n['x']+n['w']/2, n['y']),
                'bottom': (n['x']+n['w']/2, n['y']+n['h']),
                'left': (n['x'], n['y']+n['h']/2),
                'right': (n['x']+n['w'], n['y']+n['h']/2)}[side]

    def edge(self, source, target, label='', start='bottom', end='top', via=()):
        self.edges.append(dict(source=source, target=target, label=label, start=start, end=end, via=via))

    def build(self):
        width = 80 + COL * len(self.roles)
        mx = ET.Element('mxfile', host='app.diagrams.net', version='24.7.17', type='device')
        dia = ET.SubElement(mx, 'diagram', id=self.name, name=self.name.upper())
        model = ET.SubElement(dia, 'mxGraphModel', dx=str(width), dy=str(self.height+500), grid='1', gridSize='10',
                              guides='1', tooltips='1', connect='1', arrows='1', fold='1', page='1',
                              pageScale='1', pageWidth=str(width), pageHeight=str(self.height+500), math='0', shadow='0')
        root = ET.SubElement(model, 'root')
        ET.SubElement(root, 'mxCell', id='0')
        ET.SubElement(root, 'mxCell', id='1', parent='0')

        def vertex(key, text, style, x, y, w, h, parent='1'):
            c = ET.SubElement(root, 'mxCell', id=key, value=text, style=style, vertex='1', parent=parent)
            ET.SubElement(c, 'mxGeometry', x=str(x), y=str(y), width=str(w), height=str(h), **{'as': 'geometry'})

        version = 'v2 · Cập nhật sau họp · Issue #27' if self.name == 'tobe' else 'v1 · 16/11/2026 · Issue #27 · Chờ leader review'
        vertex('title', self.title+'\n'+version,
                'text;html=0;align=left;verticalAlign=middle;fontSize=20;fontStyle=1;whiteSpace=wrap;', 40, 20, width-80, 80)
        vertex('pool', 'FIXASSIST — QUY TRÌNH XỬ LÝ BUG VÀ REVIEW MR',
                'swimlane;horizontal=1;startSize=40;html=0;fillColor=#dae8fc;strokeColor=#334155;fontStyle=1;',
                40, 140, COL*len(self.roles), self.height+40)
        svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="%s" height="%s" viewBox="0 0 %s %s">' % (width, self.height+500, width, self.height+500),
               '<defs><marker id="arrow" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0 0 L10 4 L0 8 Z" fill="#334155"/></marker></defs>',
               '<rect width="100%" height="100%" fill="white"/>']

        def svgtext(x, y, value, size=15, anchor='middle', bold=False):
            lines = value.split('\n')
            first = y - (len(lines)-1)*size*0.65
            weight = 'bold' if bold else 'normal'
            svg.append('<text x="%s" y="%s" text-anchor="%s" font-family="Arial, sans-serif" font-size="%s" font-weight="%s" fill="#172033">' % (x, first, anchor, size, weight))
            for i, line in enumerate(lines):
                svg.append('<tspan x="%s" dy="%s">%s</tspan>' % (x, 0 if i == 0 else size*1.3, escape(line)))
            svg.append('</text>')

        svgtext(40, 48, self.title, 21, 'start', True)
        svgtext(40, 88, version, 15, 'start')
        if self.name == 'tobe':
            notice = 'FIXASSIST CHỈ COMMENT, KHÔNG MERGE — LEADER QUYẾT ĐỊNH'
            vertex('comment_only', notice, 'text;html=0;align=left;fontSize=16;fontStyle=1;fontColor=#9f1239;', 40, 102, width-80, 28)
            svgtext(40, 120, notice, 16, 'start', True)
        svg.append('<rect x="40" y="140" width="%s" height="40" fill="#dae8fc" stroke="#334155"/>' % (COL*len(self.roles)))
        svgtext(width/2, 165, 'FIXASSIST — QUY TRÌNH XỬ LÝ BUG VÀ REVIEW MR', 16, bold=True)
        for i, role in enumerate(self.roles):
            vertex('lane'+str(i), role, 'swimlane;horizontal=1;startSize=40;html=0;fillColor=%s;swimlaneFillColor=%s;strokeColor=#94a3b8;fontStyle=1;fontSize=15;' % (COLORS[i], COLORS[i]),
                    i*COL, 40, COL, self.height, 'pool')
            svg.append('<rect x="%s" y="180" width="340" height="%s" fill="%s" stroke="#94a3b8"/>' % (40+i*COL, self.height, COLORS[i]))
            svg.append('<path d="M%s 220 h340" stroke="#94a3b8"/>' % (40+i*COL))
            svgtext(40+i*COL+COL/2, 205, role, 16, bold=True)

        base = 'html=0;whiteSpace=wrap;align=center;verticalAlign=middle;fontSize=14;strokeColor=#334155;fillColor=#ffffff;'
        for key, n in self.nodes.items():
            x, y, w, h = n['x'], n['y']+TOP, n['w'], n['h']
            kind = n['kind']
            if kind in ('start', 'end'):
                style = 'ellipse;perimeter=ellipsePerimeter;strokeWidth=%s;' % (3 if kind == 'end' else 1.5)
                svg.append('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="white" stroke="#334155" stroke-width="%s"/>' % (x+w/2, y+h/2, w/2, h/2, 3 if kind == 'end' else 1.5))
            elif kind in ('xor','and'):
                style = 'rhombus;perimeter=rhombusPerimeter;'
                svg.append('<path d="M%s %s L%s %s L%s %s L%s %s Z" fill="white" stroke="#334155"/>' % (x+w/2,y,x+w,y+h/2,x+w/2,y+h,x,y+h/2))
            else:
                style = 'rounded=1;arcSize=15;'
                fill, stroke = ('#fff1f2', '#be123c') if n['bottleneck'] else ('white', '#334155')
                svg.append('<rect x="%s" y="%s" width="%s" height="%s" rx="12" fill="%s" stroke="%s" stroke-width="%s"/>' % (x,y,w,h,fill,stroke,2 if n['bottleneck'] else 1))
            # All BPMN flow nodes have the proper lane as parent.
            highlight = 'fillColor=#fff1f2;strokeColor=#be123c;strokeWidth=2;fontStyle=1;' if n['bottleneck'] else ''
            vertex(key, n['text'], base+style+highlight+'fontSize=%s;' % n['font'], x-(40+n['lane']*COL), n['y'], w, h, 'lane'+str(n['lane']))
            svgtext(x+w/2, y+h/2+4, n['text'], 13 if kind in ('xor','and') else n['font'])

        ports = {'top': (0.5,0), 'bottom': (0.5,1), 'left': (0,0.5), 'right': (1,0.5)}
        for i, e in enumerate(self.edges):
            a, b = ports[e['start']], ports[e['end']]
            style = 'edgeStyle=orthogonalEdgeStyle;rounded=0;html=0;endArrow=block;endFill=1;strokeColor=#334155;fontSize=13;labelBackgroundColor=#ffffff;exitX=%s;exitY=%s;entryX=%s;entryY=%s;' % (a+b)
            cell = ET.SubElement(root, 'mxCell', id='flow'+str(i), value=e['label'], style=style,
                                 edge='1', parent='1', source=e['source'], target=e['target'])
            geom = ET.SubElement(cell, 'mxGeometry', relative='1', **{'as': 'geometry'})
            if e['via']:
                array = ET.SubElement(geom, 'Array', **{'as': 'points'})
                for px, py in e['via']:
                    ET.SubElement(array, 'mxPoint', x=str(px), y=str(py+TOP))
            points = [self.anchor(e['source'], e['start'])] + list(e['via']) + [self.anchor(e['target'], e['end'])]
            # Native orthogonal routing for a simple cross-lane connection.
            if not e['via'] and points[0][0] != points[-1][0] and points[0][1] != points[-1][1]:
                p, q = points
                points = [p, (p[0], (p[1]+q[1])/2), (q[0], (p[1]+q[1])/2), q]
            svg.append('<polyline points="%s" fill="none" stroke="#334155" stroke-width="1.5"/>' % ' '.join('%s,%s' % (px,py+TOP) for px,py in points))
            # Explicit arrowheads also render in SVG viewers without marker support.
            prev, tip = points[-2], points[-1]
            dx, dy = tip[0]-prev[0], tip[1]-prev[1]
            length = (dx*dx+dy*dy)**0.5
            ux, uy = dx/length, dy/length
            arrow = [tip, (tip[0]-10*ux+4*uy,tip[1]-10*uy-4*ux),
                     (tip[0]-10*ux-4*uy,tip[1]-10*uy+4*ux)]
            svg.append('<polygon points="%s" fill="#334155"/>' % ' '.join('%s,%s' % (px,py+TOP) for px,py in arrow))
            if e['label']:
                p, q = points[0], points[1]
                tx, ty = (p[0]+q[0])/2, (p[1]+q[1])/2+TOP
                lines = e['label'].split('\n')
                tw = max(len(line) for line in lines)*7.5+12
                svg.append('<rect x="%s" y="%s" width="%s" height="%s" fill="white"/>' % (tx-tw/2,ty-14,tw,18*len(lines)+4))
                svgtext(tx,ty+3,e['label'],12)

        legend = ['Chú giải: tròn mảnh = bắt đầu; tròn đậm = kết thúc; ô bo góc = tác vụ; hình thoi X = XOR.',
                  'Mũi tên liền = sequence flow (thứ tự thực hiện các bước).',
                  'Các lane thuộc cùng pool. X = chọn một nhánh; + = tách / đồng bộ hai nhánh chạy song song.'] + self.notes
        note_y = TOP+self.height+35
        vertex('legend', '\n'.join(legend), 'text;html=0;align=left;verticalAlign=top;whiteSpace=wrap;fontSize=14;',
                40,note_y,width-80,230)
        for j, line in enumerate(legend):
            svgtext(40,note_y+20+j*27,line,14,'start')
        svg.append('</svg>')
        ET.ElementTree(mx).write(str(HERE/(self.name+'.drawio')), encoding='utf-8', xml_declaration=True)
        (HERE/(self.name+'.svg')).write_text('\n'.join(svg), encoding='utf-8')


def asis():
    d = Diagram('asis', 'Hình 3.1. BPMN AS-IS — xử lý bug và review hiện trạng',
                ['Người báo lỗi / Kiểm thử', 'Dev', 'Leader review'], 1470,
                ['Nguồn: docs/asis_interview.md, phỏng vấn leader 06/11/2026 (Q1–Q13).',
                 'Nhánh kiểm tra chưa đạt → sửa lại là mô hình hóa cần leader duyệt; chưa rõ người test staging.',
                 'Phát hiện regression sau merge → báo bug lại; xử lý bug chưa tái hiện được: chờ Q02, không tự suy diễn.',
                 'Ô viền đỏ: điểm nghẽn hiện trạng (tái hiện thủ công; review ảnh hưởng chưa có checklist).',
                 'Thời gian xử lý bug theo phỏng vấn: bug nhỏ vài giờ; bug lớn 1–2 ngày (không phải thời gian review).'])
    d.node('A00',0,70,'','start')
    d.node('A01',0,160,'BE báo bug qua chat\nKèm file / input lỗi')
    d.node('A02',1,160,'Tiếp nhận bug\nGhi trên nhóm chat')
    d.node('A03',1,280,'ĐIỂM NGHẼN 1\nTái hiện thủ công\nbằng debugger với file lỗi',bottleneck=True)
    d.node('A04',1,400,'Sửa code\nCó thể nhờ Claude')
    d.node('A05',1,520,'Đọc patch, debug lại\nViết/chạy test code cũ & mới')
    d.node('A06',1,650,'X\nKiểm tra\nđạt?','xor')
    d.node('A07',1,790,'Commit\nMở / cập nhật MR GitLab')
    d.node('A08',2,790,'ĐIỂM NGHẼN 2: chưa checklist\nReview ảnh hưởng: IDE tìm caller\nCheckout, chạy thử / debug',bottleneck=True)
    d.node('A09',2,920,'X\nChấp\nthuận?','xor')
    d.node('A10',2,1070,'Merge dev → staging')
    d.node('A11',0,1070,'Kiểm thử staging')
    d.node('A12',0,1200,'X\nCó\nregression?','xor')
    d.node('A13',0,1370,'','end')
    d.edge('A00','A01'); d.edge('A01','A02',start='right',end='left')
    for a,b in [('A02','A03'),('A03','A04'),('A04','A05'),('A05','A06')]: d.edge(a,b)
    d.edge('A06','A07','Có')
    d.edge('A06','A04','Chưa',start='left',end='left',via=[(400,692),(400,436)])
    d.edge('A07','A08',start='right',end='left'); d.edge('A08','A09')
    d.edge('A09','A04','Yêu cầu sửa',start='right',end='right',via=[(1035,962),(1035,436)])
    d.edge('A09','A10','Có')
    d.edge('A10','A11',start='left',end='right')
    d.edge('A11','A12'); d.edge('A12','A13','Không')
    d.edge('A12','A01','Có: báo lại',start='left',end='left',via=[(65,1242),(65,196)])
    return d


def tobe():
    d = Diagram('tobe','Hình 3.2. BPMN TO-BE — kiểm chứng patch với FixAssist',
                ['Người báo lỗi / Kiểm thử','Dev','FixAssist','Leader review'],2770,
                ['SAU HỌP: thêm Validator G1; tối đa 8 lần thử tổng cộng (không phải 8 lần retry sau lần đầu).',
                 'Timeout riêng cho sinh patch/test và chạy test; số giây chưa chốt. Timeout không phải FAIL@B hợp lệ.',
                 'G2: rule-based và LLM chạy song song trên cùng B/S; chờ cả hai hoàn tất hoặc ghi timeout/lỗi.',
                 'Rule trả HIGH → kết quả giữ HIGH dù LLM đánh giá thấp hơn; giữ bằng chứng riêng từng nhánh.',
                 'Đây là quy trình mục tiêu sau họp; mã hiện tại chưa có đủ luồng 8 lần / G2 LLM song song.'])
    d.node('T00',0,70,'','start')
    d.node('T01',0,160,'Báo bug qua chat\nInput, actual, expected')
    d.node('T02',1,160,'Chuẩn hóa BugSpec\nCommit B, mô tả, files')
    d.node('T03',2,160,'Bắt đầu lượt kiểm chứng\nĐặt bộ đếm k = 0; tối đa 8 lần')
    d.node('T04',2,290,'Agent sinh patch (k = k + 1)\nTimeout sinh code/test')
    d.node('TV',2,420,'Cổng 1: Validator sinh/kiểm test\nChọn test tái hiện lỗi')
    d.node('T05',2,550,'Cổng 1: chạy cùng test B và S\nTimeout chạy test, lưu log')
    d.node('T06',2,680,'X\nFAIL B\nPASS S?','xor')
    d.node('T07',2,840,'X\nk < 8?','xor')
    d.node('T08',2,980,'Feedback lỗi / timeout / test yếu\nSinh lại patch và/hoặc test')
    d.node('T09',1,846,'Trả lỗi: hết 8 lần chưa đạt\nKèm log và lý do cuối cùng')
    d.node('T10',1,980,'','end')
    d.node('T11',2,1140,'+\nCổng 2\nTách','and')
    d.node('TR',2,1310,'Rule-based\nAST / signature\nCaller / binding\nNhãn + bằng chứng',x=810,width=132,height=100,font=12)
    d.node('TL',2,1310,'LLM kiểm tra\nảnh hưởng code\nNgữ nghĩa / caller\nNhãn + giải thích',x=970,width=132,height=100,font=12)
    d.node('TJ',2,1510,'+\nĐồng bộ','and')
    d.node('T12',2,1670,'Tổng hợp rule + LLM, log G1\nRule HIGH → luôn giữ HIGH')
    d.node('T13',1,1800,'Mở / cập nhật MR\nĐính kèm bằng chứng')
    d.node('T14',2,1800,'Comment trên MR\nChỉ comment, không merge')
    d.node('T15',3,1800,'Review patch và bằng chứng\nKiểm tra thêm theo rủi ro')
    d.node('T16',3,1950,'X\nChấp\nthuận?','xor')
    d.node('T17',1,2110,'Sửa theo ý kiến review\nBắt đầu lượt chạy mới')
    d.node('T18',3,2270,'Reviewer merge\ndev → staging')
    d.node('T19',0,2270,'Kiểm thử staging')
    d.node('T20',0,2410,'X\nCó\nregression?','xor')
    d.node('T21',0,2630,'','end')
    d.edge('T00','T01'); d.edge('T01','T02',start='right',end='left')
    d.edge('T02','T03',start='right',end='left'); d.edge('T03','T04'); d.edge('T04','TV'); d.edge('TV','T05'); d.edge('T05','T06')
    d.edge('T06','T07','Chưa / timeout')
    d.edge('T07','T08','Có'); d.edge('T08','T04',start='left',end='left',via=[(735,1016),(735,326)])
    d.edge('T07','T09','Không: k = 8',start='left',end='right'); d.edge('T09','T10')
    d.edge('T06','T11','Đạt',start='right',end='top',via=[(1045,722),(1045,1100),(890,1100)])
    d.edge('T11','TR',start='left',end='top',via=[(810,1182)])
    d.edge('T11','TL',start='right',end='top',via=[(970,1182)])
    d.edge('TR','TJ',start='bottom',end='left',via=[(810,1552)])
    d.edge('TL','TJ',start='bottom',end='right',via=[(970,1552)])
    d.edge('TJ','T12')
    d.edge('T12','T13',start='left',end='top',via=[(550,1706)])
    d.edge('T13','T14',start='right',end='left'); d.edge('T14','T15',start='right',end='left')
    d.edge('T15','T16'); d.edge('T16','T18','Có')
    d.edge('T16','T17','Yêu cầu sửa',start='left',end='right',via=[(1080,1992),(1080,2146)])
    d.edge('T17','T03','Lượt mới',start='left',end='top',via=[(395,2146),(395,120),(890,120)])
    d.edge('T18','T19',start='left',end='right'); d.edge('T19','T20')
    d.edge('T20','T21','Không')
    d.edge('T20','T01','Có: báo lại',start='left',end='left',via=[(65,2452),(65,196)])
    return d


if __name__ == '__main__':
    for diagram in (asis(), tobe()):
        diagram.build()
        print('%s: %d nodes, %d sequence flows' % (diagram.name, len(diagram.nodes), len(diagram.edges)))
