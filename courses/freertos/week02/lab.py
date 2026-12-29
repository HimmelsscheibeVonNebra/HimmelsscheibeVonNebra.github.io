# 2주차: FreeRTOSConfig.h 값 읽기, pdMS_TO_TICKS, 명명 규칙, 힙이 모자랄 때의 xTaskCreate
CONFIG = {"configTICK_RATE_HZ": 100, "configMAX_PRIORITIES": 5,
          "configMINIMAL_STACK_SIZE": 128, "configTOTAL_HEAP_SIZE": 4096}
WORD_BYTES = 4          # 32비트 MCU 가정: 스택 깊이는 워드 단위
TCB_BYTES = 96          # 모형에서 가정한 TCB 크기(실제 값은 포트와 설정에 따라 다르다)
pdPASS, errCOULD_NOT_ALLOCATE_REQUIRED_MEMORY = 1, -1

PREFIX = [("prv", "파일 내부(static) 함수"), ("pv", "void *"), ("pc", "char *"), ("ux", "UBaseType_t"),
          ("ul", "uint32_t"), ("v", "void"), ("x", "BaseType_t 또는 핸들·구조체 타입"), ("e", "열거형")]


def ms_to_ticks(ms, hz):
    return ms * hz // 1000                      # pdMS_TO_TICKS 의 정수 나눗셈


def read_name(name):
    for prefix, meaning in PREFIX:
        if name.startswith(prefix) and name[len(prefix)].isupper():
            rest = name[len(prefix):]
            module = next(m for m in ("Queue", "Semaphore", "Timer", "Port", "Task") if m in rest)
            return meaning, module
    raise ValueError(name)


print("ms →  틱   1000Hz  100Hz   10Hz")
for ms in (1, 5, 10, 250, 1000):
    print(f"{ms:>5} ms {ms_to_ticks(ms, 1000):>8} {ms_to_ticks(ms, 100):>6} {ms_to_ticks(ms, 10):>6}")

hz = CONFIG["configTICK_RATE_HZ"]
print(f"틱 주기 = {1000 // hz} ms, 우선순위 범위 = 0 ~ {CONFIG['configMAX_PRIORITIES'] - 1}")

print("함수 이름 → 반환 타입 / 모듈")
for name in ("vTaskDelay", "xTaskCreate", "uxTaskPriorityGet", "pcTaskGetName", "pvPortMalloc",
             "ulTaskNotifyTake", "xQueueReceive", "prvIdleTask"):
    meaning, module = read_name(name)
    print(f"  {name:<18} {meaning:<32} {module}")

free, created = CONFIG["configTOTAL_HEAP_SIZE"], 0
need = CONFIG["configMINIMAL_STACK_SIZE"] * WORD_BYTES + TCB_BYTES
print(f"태스크 하나에 필요한 힙(모형) = {CONFIG['configMINIMAL_STACK_SIZE']} 워드 × {WORD_BYTES} + {TCB_BYTES} = {need} 바이트")
for n in range(1, 9):
    result = pdPASS if free >= need else errCOULD_NOT_ALLOCATE_REQUIRED_MEMORY
    if result == pdPASS:
        free, created = free - need, created + 1
    print(f"  xTaskCreate #{n}: 반환 {result:>2}, 남은 힙 {free}")

assert ms_to_ticks(1, 100) == 0 and ms_to_ticks(250, 100) == 25 and ms_to_ticks(250, 1000) == 250
assert read_name("uxTaskPriorityGet") == ("UBaseType_t", "Task")
assert read_name("pvPortMalloc") == ("void *", "Port")
assert (need, created, free) == (608, 6, 448)
print("PASS 100Hz 에서 pdMS_TO_TICKS(1)=0, 4096바이트 힙에는 태스크 6개까지 생성")
