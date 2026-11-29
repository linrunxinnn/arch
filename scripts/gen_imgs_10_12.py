#!/usr/bin/env python3
"""生成作业10至12的摘要及流水线时空图。"""
from PIL import Image, ImageDraw, ImageFont
from gen_imgs_5_8 import generate, ROOT, FONT, BG, NAVY, INK

DATA = {
10: [
('5.1  动态调度与多指令流出', [
 '动态调度：硬件按操作数和资源的就绪情况决定执行时机。',
 '动态分支预测：利用历史预测方向和目标，验证、更新并恢复。',
 '超标量：每个时钟周期流出多条标量指令。',
 '超流水：细分流水级，每个原周期分时流出多条指令。',
 'VLIW：编译器把多个并行操作安排到一个长指令字中。']),
('5.5  动态分支预测', [
 '目的：减少控制相关停顿，保持取指和流出的连续性。',
 '关键：识别分支、预测方向、提供目标地址、更新与错误恢复。',
 'BHT 提供方向信息，BTB 提供目标信息。']),
('5.8  CPI 与方案比较', [
 '分支平均附加周期 = 0.9×0.1×4 + 0.1×3 = 0.66。',
 'CPI = 1 + 0.15×0.66 = 1.099。',
 '固定两周期延迟：CPI = 1 + 0.15×2 = 1.30。',
 'BTB 加速比 = 1.30/1.099 ≈ 1.1829，性能提高约 18.29%。']),
('5.11  连续处理 12 条独立指令', [
 '三段标量流水：T = (3+12-1)Δt = 14Δt。',
 '四发射超标量：T = (3+3-1)Δt = 5Δt，S = 2.8。',
 '四槽 VLIW：12 个操作组成 3 个长字，T = 5Δt，S = 2.8。',
 '四倍超流水：12 级，T = (12+12-1)Δt/4 = 5.75Δt。',
 '超流水加速比 = 56/23 ≈ 2.4348；完整时空图见正文。'])],
11: [
('6.1  指令调度、关键路径、补偿代码', [
 '指令调度：保持语义，重排指令，减少停顿并开发并行性。',
 '关键路径：依赖图中决定最短完成时间的最长延迟路径。',
 '补偿代码：跨块移动指令后，在相应控制路径补足必要操作。']),
('6.6  至少合并 4 个循环体', [
 '展开因子为 4，即在原循环体外再复制 3 次。',
 'load：第 1、2、3、4 周期；add：第 3、4、5、6 周期。',
 '指针减 32：第 5 周期；store：第 6、7、8、10 周期。',
 '分支：第 9 周期；最后一条 store 填入分支延迟槽。',
 '更新后 store 偏移：32、24、16、8，仍写回原元素地址。',
 '10 周期处理 4 个元素，平均 2.5 周期/元素。']),
('6.8  两个循环体的点积调度', [
 '两数组指针同步递减；第二条地址更新应操作 R2。',
 'load：第 1、2、3、5 周期；mul：第 4、7 周期。',
 'add：第 8、12 周期；仍按原顺序更新同一个 F2。',
 'R1 减 16：第 6 周期；R2 两次减 8：第 9、10 周期。',
 '分支：第 11 周期；第 12 周期 add 填入延迟槽。',
 '12 周期处理 2 个元素，平均 6 周期/元素，无 NOP。'])],
12: [
('6.1、6.7  软件方法与 GCD 测试', [
 '相关距离：生产者和消费者所在循环迭代的距离。',
 '高度消减：重组依赖图，缩短关键路径。',
 '软流水：把不同原迭代的操作拼成重叠执行的循环内核。',
 'i = 2k+2；写 a[2k+2]，读 a[2k+1]。',
 '2k+2 = 2l+1 → 2k-2l = -1，gcd(2,2) 不整除 -1。',
 '不存在循环携带的真数据相关，可并行处理各偶数元素。']),
('9.1、9.2  互连函数', [
 '连接函数：源端口编号到目标端口编号的映射。',
 '网络直径：所有节点对之间最短路径长度的最大值。',
 'Cube_3(0110) = 1110；σ低3位(0110) = 0101。',
 'β(0110) = 0110；ρ高2位(0110) = 1010。']),
('9.9（1）  5 位编号的计算', [
 'Cube_2(12)=8；σ(8)=16；β(9)=24；PM2I(+3)(28)=4。',
 'Cube_0(σ(4))=9；σ(Cube_0(18))=7。']),
('9.9（2）（3）  路径与结构参数', [
 '正向混洗交换网：每步交换或洗牌，直径为 9。',
 '5→4→8→9→18→19→7，共 6 步，且为最短路径。',
 '循环移数网：邻居为 x±1、±2、±4、±8、+16（模32）。',
 '节点度为 9，直径为 3。',
 '距 2 号节点最远：13、15、21、23，最短距离均为 3。'])]
}

def pipeline():
    width, height = 1500, 2020
    im = Image.new('RGB', (width,height), BG)
    d = ImageDraw.Draw(im)
    f=ImageFont.truetype(FONT,22); h=ImageFont.truetype(FONT,29)
    title=ImageFont.truetype(FONT,36); small=ImageFont.truetype(FONT,18)
    d.text((45,25),'习题 5.11 · 12 条指令的流水线时空图',font=title,fill=NAVY)
    d.text((45,82),'林润鑫 | 3124004588 | 软件工程4班；横轴单位：Δt',font=f,fill=INK)
    colors=['#4c78a8','#e3a34b','#419b8c']
    x0=115; scale=90; rowh=25
    panels=[('标量流水：14Δt',lambda i:i,False),
            ('四发射超标量：5Δt',lambda i:i//4,False),
            ('四槽 VLIW：三个长指令字，5Δt',lambda i:i//4,False),
            ('四倍细分超流水：5.75Δt',lambda i:i/4,True)]
    for k,(label,start,sub) in enumerate(panels):
        y0=180+k*450
        d.text((45,y0-45),label,font=h,fill=NAVY)
        for t in range(15):
            x=x0+t*scale
            d.line((x,y0-6,x,y0+12*rowh+4),fill='#d7dadd',width=1)
            d.text((x-7,y0+12*rowh+12),str(t),font=small,fill=INK)
        for i in range(12):
            y=y0+i*rowh
            d.text((52,y),f'I{i+1}',font=small,fill=INK)
            for stage,ch in enumerate('FDE'):
                a=x0+(start(i)+stage)*scale;b=a+scale
                d.rectangle((a+1,y,b-1,y+rowh-3),fill=colors[stage])
                if sub:
                    for j in range(1,4):
                        xx=a+j*scale/4
                        d.line((xx,y,xx,y+rowh-3),fill='#ffffff',width=1)
                d.text((a+36,y-1),ch,font=small,fill='white')
        d.text((x0,y0+12*rowh+44),'F：取指    D：分析    E：执行',font=small,fill=INK)
    path=ROOT/'imgs'/'10_pipeline.png';im.save(path,optimize=True)
    assert path.stat().st_size<1_000_000
    print(path.name,im.size,path.stat().st_size)

if __name__=='__main__':
    for n,sections in DATA.items():generate(n,sections)
    pipeline()
