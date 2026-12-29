# 14주차 모형: 메모리 안의 파일(열기 옵션), UTF-8 바이트, CSV 줄 <-> 레코드, 날짜 계산
# 실제 파일 대신 dict 를 디스크로 쓴다. 날짜는 LocalDate 처럼 1970-01-01 부터의 날수로 바꿔 계산한다.
disk = {}                                          # 경로 -> 바이트열

def write_string(path, text, append=False):        # Files.writeString(path, text[, CREATE, APPEND])
    data = text.encode("utf-8")
    disk[path] = disk.get(path, b"") + data if append else data     # 기본은 덮어쓰기
    return len(data)

def read_all_lines(path):                          # Files.readAllLines(path)
    if path not in disk:
        raise FileNotFoundError(f"NoSuchFileException: {path}")
    return disk[path].decode("utf-8").splitlines()

def from_csv(line):                                # "이름,점수" -> 레코드
    name, score = [part.strip() for part in line.split(",")]
    return name, int(score)                        # 숫자가 아니면 ValueError (Java 는 NumberFormatException)

def to_csv(record):
    return f"{record[0]},{record[1]}"

def is_leap(y):
    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)

def epoch_day(y, m, d):                            # LocalDate.of(y, m, d).toEpochDay()
    days = sum(366 if is_leap(k) else 365 for k in range(1970, y))
    days += sum([31, 29 if is_leap(y) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][:m - 1])
    return days + d - 1

n1 = write_string("memo.txt", "자바\n")
write_string("memo.txt", "입출력\n", append=True)
print(f'"자바\\n" 은 문자 3개, UTF-8 {n1}바이트 / memo.txt = {read_all_lines("memo.txt")}')
write_string("memo.txt", "새 내용\n")              # 옵션 없이 쓰면 앞 내용이 사라진다
assert n1 == 7 and read_all_lines("memo.txt") == ["새 내용"]
try:
    read_all_lines("none.txt")
except FileNotFoundError as e:
    print(e)

write_string("scores.csv", "kim,90\nlee,abc\npark, 75\nchoi,82\n")
records, skipped = [], []
for number, line in enumerate(read_all_lines("scores.csv"), 1):
    try:
        records.append(from_csv(line))
    except ValueError:
        skipped.append(number)                     # 잘못된 줄은 건너뛰고 경고한다
        print(f"경고: {number}번째 줄 '{line}' 을 건너뜀")
mean = sum(score for _, score in records) / len(records)
write_string("report.txt", f"인원 {len(records)}명, 평균 {mean:.1f}\n")
print("레코드:", records, "->", read_all_lines("report.txt")[0])
assert [from_csv(to_csv(r)) for r in records] == records and skipped == [2] and round(mean, 1) == 82.3

due, today = (2026, 3, 2), (2026, 3, 9)
late = epoch_day(*today) - epoch_day(*due)         # ChronoUnit.DAYS.between(due, today)
print(f"epochDay: 반납 예정일 {epoch_day(*due)}, 오늘 {epoch_day(*today)} -> 연체 {late}일, 연체료 {min(late * 100, 3000):,}원")
print(f"2024-02-28 의 2일 뒤는 3월 {epoch_day(2024, 2, 28) + 2 - epoch_day(2024, 3, 1) + 1}일 (윤년이라 2월 29일이 있다)")
assert epoch_day(1970, 1, 1) == 0 and epoch_day(2026, 3, 2) == 20514 and late == 7
assert epoch_day(2024, 3, 1) - epoch_day(2024, 2, 28) == 2 and epoch_day(2026, 3, 1) - epoch_day(2026, 2, 28) == 1
print(f"PASS 이어 쓰기와 덮어쓰기, CSV {len(records)}줄 평균 {mean:.1f}({len(skipped)}줄 건너뜀), 3월 2일 -> 3월 9일은 {late}일 연체")
