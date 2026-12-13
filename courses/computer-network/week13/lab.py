def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


def decode(chunks):
    pending = b''
    messages = []
    for chunk in chunks:
        *complete, pending = (pending + chunk).split(b'\n')
        messages.extend(complete)
    return messages, pending
check(decode([b'ab', b'c\nd', b'ef\n']), ([b'abc', b'def'], b''))
check(decode([b'abc\ndef\n']), ([b'abc', b'def'], b''))
