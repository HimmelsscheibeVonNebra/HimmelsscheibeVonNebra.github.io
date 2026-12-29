# 15주차 · 접근성과 색 대비: WCAG 상대 휘도와 대비율 검사기
PAIRS = [("검정 / 흰색", "#000000", "#FFFFFF"), ("회색 767676 / 흰색", "#767676", "#FFFFFF"),
         ("회색 777777 / 흰색", "#777777", "#FFFFFF"), ("빨강 / 흰색", "#FF0000", "#FFFFFF"),
         ("흰색 / 파랑", "#FFFFFF", "#0000FF"), ("노랑 / 흰색", "#FFFF00", "#FFFFFF"),
         ("빨강 / 초록", "#FF0000", "#00FF00")]             # (이름, 글자색, 배경색)
AA_NORMAL, AA_LARGE, AAA_NORMAL, AAA_LARGE = 4.5, 3.0, 7.0, 4.5


def parse(hex_color):                                  # "#RRGGBB" -> (R, G, B) 0~255
    return tuple(int(hex_color[i:i + 2], 16) for i in (1, 3, 5))


def channel(c8, threshold=0.04045):                    # sRGB 부호값의 선형화 (문턱값 0.04045)
    c = c8 / 255
    return c / 12.92 if c <= threshold else ((c + 0.055) / 1.055) ** 2.4


def luminance(hex_color):                              # 상대 휘도 L = 0.2126 R + 0.7152 G + 0.0722 B
    r, g, b = (channel(c) for c in parse(hex_color))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(color1, color2):                          # (밝은 쪽 + 0.05) / (어두운 쪽 + 0.05), 1 ~ 21
    l1, l2 = sorted((luminance(color1), luminance(color2)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def verdict(ratio):
    return ("AAA" if ratio >= AAA_NORMAL else "AA" if ratio >= AA_NORMAL else "큰 글자만 AA" if ratio >= AA_LARGE
            else "불합격")


print("글자 / 배경            L(글자)  L(배경)  대비율    판정(본문 글자 기준)")
table = {}
for name, fg, bg in PAIRS:
    table[name] = ratio = contrast(fg, bg)
    print(f"{name:16s}\t{luminance(fg):.4f}   {luminance(bg):.4f}  {ratio:6.2f}:1  {verdict(ratio)}")
assert abs(table["검정 / 흰색"] - 21) < 1e-9
assert round(table["회색 767676 / 흰색"], 2) == 4.54 and round(table["회색 777777 / 흰색"], 2) == 4.48
assert round(table["빨강 / 흰색"], 2) == 4.00 and round(table["흰색 / 파랑"], 2) == 8.59
assert contrast("#123456", "#ABCDEF") == contrast("#ABCDEF", "#123456")   # 순서와 무관

# 흰 배경에서 AA(4.5:1)를 만족하는 가장 밝은 회색을 찾는다
lightest = max(g for g in range(256) if contrast(f"#{g:02X}{g:02X}{g:02X}", "#FFFFFF") >= AA_NORMAL)
print(f"흰 배경 본문 글자로 쓸 수 있는 가장 밝은 회색: {lightest} = #{lightest:02X}{lightest:02X}{lightest:02X}")
assert lightest == 0x76

# 문턱값 0.04045 와 WCAG 문서의 예전 표기 0.03928 은 8비트 값에서는 같은 결과를 낸다
same = all(channel(c) == channel(c, 0.03928) for c in range(256))
print(f"10/255 = {10 / 255:.5f}, 11/255 = {11 / 255:.5f} -> 두 문턱값 사이에 8비트 값이 없다: {same}")
assert same

# 색만으로 구별하면 안 되는 이유: 빨강과 초록은 색상은 다르지만 휘도 대비는 낮다
print(f"빨강 / 초록 대비율 {table['빨강 / 초록']:.2f}:1, 노랑 / 흰색 {table['노랑 / 흰색']:.2f}:1")
assert table["빨강 / 초록"] < AA_LARGE and table["노랑 / 흰색"] < 1.1
print("PASS 검정/흰색 21:1, #767676 4.54:1 합격, #777777 4.48:1 불합격, 가장 밝은 회색 118")
