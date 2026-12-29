# 1주차 · 래스터 영상과 색: 8비트 RGB, sRGB 전달 함수, 휘도
WIDTH, HEIGHT = 640, 480          # 프레임버퍼 크기 (화소)
PIXEL = (255, 128, 0)             # 8비트 RGB 한 화소
RAMP = " .:-=+*#%@"               # 어두움 -> 밝음 (문자 10단계)


def srgb_to_linear(c):            # 부호값(0~1) -> 선형 빛의 세기(0~1)
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def linear_to_srgb(v):            # 선형 빛의 세기 -> 부호값
    return 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055


def to8(c):                       # 0~1 -> 0~255 반올림
    return int(c * 255 + 0.5)


def luminance(rgb8):              # 선형 RGB 의 가중합 (sRGB 원색 기준)
    r, g, b = (srgb_to_linear(c / 255) for c in rgb8)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ramp_char(v):                 # 0~1 값을 문자 하나로
    return RAMP[min(len(RAMP) - 1, int(v * len(RAMP)))]


packed = (PIXEL[0] << 16) | (PIXEL[1] << 8) | PIXEL[2]
print(f"화소 {PIXEL} -> 0x{packed:06X}, 프레임버퍼 {WIDTH}x{HEIGHT}x3 = {WIDTH * HEIGHT * 3} 바이트")
assert packed == 0xFF8000 and WIDTH * HEIGHT * 3 == 921600

print("부호값  부호/255  선형 세기")
for code in (0, 10, 11, 64, 128, 188, 255):
    print(f"{code:5d}  {code / 255:8.4f}  {srgb_to_linear(code / 255):9.4f}")
assert all(to8(linear_to_srgb(srgb_to_linear(k / 255))) == k for k in range(256))  # 왕복

# 검은 화소(0)와 흰 화소(255)를 1:1 로 섞기: 부호값 평균과 선형 평균의 차이
naive = to8((0 / 255 + 255 / 255) / 2)                      # 부호값 평균 127.5 -> 128
correct = to8(linear_to_srgb((srgb_to_linear(0) + srgb_to_linear(1)) / 2))
print(f"부호값 평균 {naive} (선형 {srgb_to_linear(naive / 255):.4f}), 선형 평균 0.5 -> 부호값 {correct}")
assert naive == 128 and correct == 188
assert abs(srgb_to_linear(128 / 255) - 0.2159) < 5e-5

print("색        휘도 Y   회색 부호값")
for name, rgb in (("빨강", (255, 0, 0)), ("초록", (0, 255, 0)), ("파랑", (0, 0, 255)),
                  ("주황", PIXEL), ("흰색", (255, 255, 255))):
    y = luminance(rgb)
    print(f"{name}  {str(rgb):16s} {y:.4f}   {to8(linear_to_srgb(y)):3d}")
assert abs(luminance((255, 255, 255)) - 1.0) < 1e-12
assert to8(linear_to_srgb(luminance((0, 255, 0)))) == 220

# 16칸 띠: 위는 부호값을 같은 간격으로, 아래는 선형 세기를 같은 간격으로 나눈 뒤 부호화
codes = [i / 15 for i in range(16)]
print("부호값 등간격 |" + "".join(ramp_char(c) for c in codes) + "|")
print("선형   등간격 |" + "".join(ramp_char(linear_to_srgb(c)) for c in codes) + "|")
assert linear_to_srgb(codes[1]) > 0.28          # 선형 1/15 은 부호값으로는 이미 0.28 이상
print("PASS 8비트 RGB 묶기, sRGB 왕복 변환, 선형 평균 188, 휘도 가중합")
