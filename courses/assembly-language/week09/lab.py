# 9주차: int 0x80 의 약속을 지키는 작은 커널. eax = 번호, ebx·ecx·edx = 인자, 반환 eax = 결과 또는 -errno (단순화한 모형)
ENOENT, EBADF, EFAULT, ENOSYS = 2, 9, 14, 38
FILES = {"/etc/motd": b"hello, syscall\n"}
user = {0x804A000: bytearray(b"/etc/motd\0"), 0x804B000: bytearray(8)}   # 사용자 메모리: 주소 -> 버퍼
fds = {0: [b"", 0], 1: None, 2: None}     # 열린 파일: fd -> [내용, 위치], 1·2 는 출력
out = bytearray()
log = []


def cstring(addr):
    return bytes(user[addr]).split(b"\0")[0].decode()


def int80(eax, ebx=0, ecx=0, edx=0):
    """syscall_32.tbl 의 번호 일부만 안다: 1 exit, 3 read, 4 write, 5 open, 6 close, 20 getpid."""
    if eax == 20:
        ret = 1234
    elif eax == 5:                                    # open(path, flags)
        if ebx not in user:
            ret = -EFAULT
        elif cstring(ebx) not in FILES:
            ret = -ENOENT
        else:
            ret = max(fds) + 1                        # 이 모형은 번호를 다시 쓰지 않는다
            fds[ret] = [FILES[cstring(ebx)], 0]
    elif eax == 6:
        ret = 0 if fds.pop(ebx, "x") != "x" else -EBADF
    elif eax in (3, 4):                               # read(fd, buf, n) / write(fd, buf, n)
        if ebx not in fds or (eax == 4) != (fds[ebx] is None):
            ret = -EBADF
        elif ecx not in user:
            ret = -EFAULT
        elif eax == 3:
            data, pos = fds[ebx]
            chunk = data[pos:pos + min(edx, len(user[ecx]))]
            user[ecx][:len(chunk)] = chunk
            fds[ebx][1] += len(chunk)
            ret = len(chunk)                          # 0 이면 파일의 끝
        else:
            out.extend(user[ecx][:edx])
            ret = edx
    elif eax == 1:
        ret = None                                    # exit 는 돌아오지 않는다
    else:
        ret = -ENOSYS
    log.append((eax, ret))
    return ret


def libc_ret(r):
    """musl __syscall_ret: -4095..-1 이면 errno 에 넣고 -1 을 돌려준다."""
    return (-1, -r) if -4095 <= r <= -1 else (r, 0)


print("1) 틀린 호출의 반환값 (eax 그대로 / libc 가 바꾼 뒤)")
for name, args in [("write(99, buf, 1)", (4, 99, 0x804B000, 1)), ("write(1, 0x1, 1)", (4, 1, 1, 1)),
                   ("syscall 999", (999,)), ("getpid()", (20,))]:
    r = int80(*args)
    print(f"   {name:<18} eax={r:<6} libc: 반환 {libc_ret(r)[0]}, errno {libc_ret(r)[1]}")
assert [r for _, r in log] == [-9, -14, -38, 1234] and libc_ret(-9) == (-1, 9)

print("2) mycat: open -> (read -> write) 반복 -> close, 버퍼는 8바이트")
log.clear()
fd = int80(5, 0x804A000, 0)
while (n := int80(3, fd, 0x804B000, 8)) > 0:
    int80(4, 1, 0x804B000, n)
int80(6, fd)
print("   (번호, 반환):", log)
print("   표준 출력:", bytes(out))
assert fd == 3 and [r for no, r in log if no == 3] == [8, 7, 0] and bytes(out) == FILES["/etc/motd"]
assert int80(3, fd, 0x804B000, 8) == -EBADF           # 닫은 fd 로 읽으면 EBADF
print("PASS 오류 세 가지의 -errno, libc 의 -1/errno 변환, 8바이트씩 읽는 mycat 의 시스템 콜 열을 확인했다")
