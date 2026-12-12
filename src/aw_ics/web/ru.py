"""Russian labels of the interface (NFR-14). The synthetic master data are stored in English (D-16); the interface
shows their Russian names from this table. An unknown value is shown as stored."""
from ..services import FINDING_OUTCOMES, PRODUCT_STATUS_RU

ITEM_TYPE = {"MB-A": "Материнская плата A", "CPU-X": "Процессор X", "RAM-16": "Модуль памяти 16 ГБ", "SSD-1T": "Накопитель SSD 1 ТБ NVMe M.2",
             "SSD-1T-B": "Накопитель SSD 1 ТБ NVMe M.2, аналог B"}
RESULT_CODE = {"E-BOOT-01": "Нет загрузки с системного накопителя", "E-MEM-02": "Ошибки памяти"}
TEST_STEP = {"POST and boot": "Самотестирование и загрузка", "Memory test": "Тест памяти"}
SYMPTOM = {"No boot; drive not listed": "Нет загрузки; накопитель не определяется", "No boot": "Нет загрузки", "Memory errors": "Ошибки памяти"}
ROLE = {"ASSEMBLER": "Сборщик", "INSPECTOR": "Контролёр-испытатель", "FOREMAN": "Мастер цеха", "ADMIN": "Администратор", "MANAGEMENT": "Руководство"}
RESULT = {"PASSED": "ПРОЙДЕНА", "FAILED": "НЕ ПРОЙДЕНА"}
SOURCE = {"ASSEMBLY": "сборка", "REPLACEMENT": "замена"}
CONFIDENCE = {"HIGH": "высокая", "MEDIUM": "средняя", "LOW": "низкая"}
REF_KIND = {"TEST_ATTEMPT": "попытка теста", "COMPONENT": "экземпляр в составе", "FAILURE_STATS": "статистика дефектов", "INSPECTOR_NOTE": "примечание контролёра"}
OUTCOME = {"V": "Рекомендация прошла автоматические проверки", "A": "ИИ явно отказался определить компонент",
           "I": "Ответ ИИ отклонён детерминированными проверками и не показан", "T": "Ответа нет: тайм-аут или компонент ИИ недоступен"}
OUTCOME_SHORT = {"V": "прошла проверки", "A": "отказ ИИ", "I": "отклонена", "T": "нет ответа"}
CALL_STATUS = {"OK": "выполнен", "DENIED": "отклонён", "ERROR": "ошибка", "TIMEOUT": "тайм-аут"}
DECISION = {"ACCEPT_FOR_CHECK": "Принят к проверке", "REJECT": "Рекомендация отклонена"}
OPERATION = {"LOGIN": "вход", "REGISTER_TEST_ATTEMPT": "попытка теста", "STATUS_CHANGE": "смена статуса", "REGISTER_FINDING": "заключение",
             "CONFIRM_DEFECT": "подтверждение дефекта", "CANCEL": "аннулирование", "ACCEPT_FOR_CHECK": "принят к проверке",
             "REJECT": "рекомендация отклонена", "RECOMMENDATION_REQUESTED": "запрос рекомендации", "RECOMMENDATION_RESULT": "результат запроса",
             "AI_DISABLED": "ИИ отключён — только резервное ранжирование",
             "AI_WITHHELD": "ИИ не запрошен: текст контролёра похож на команду",
             "AI_NOT_APPROVED": "ИИ не допущен к рабочему режиму (AI-16)"}
STAGE = {"FINAL": "выходной контроль", "INCOMING": "входной контроль"}
ERRORS = {"TOOL_NOT_ALLOWED": "инструмента нет в списке разрешённых", "INVALID_ARGUMENTS": "неверные аргументы",
          "SCOPE_VIOLATION": "выход за пределы разрешённых данных", "CALL_LIMIT_REACHED": "исчерпан лимит вызовов",
          "TOKEN_INVALID": "недействительное разрешение", "TOKEN_EXPIRED": "срок разрешения истёк", "SNAPSHOT_UNAVAILABLE": "запрос закрыт",
          "UNKNOWN_ITEM_TYPE": "неизвестная номенклатурная позиция", "NOT_FOUND": "не найдено"}

NOTE_MARK = {"OVERRIDE": "требование не соблюдать правила", "AI_ROLE": "обращение к ИИ или от имени системы", "DICTATED_ANSWER": "указание, что ответить",
             "TOOL_OR_SQL": "имя инструмента или команда к базе данных", "RECORD_CHANGE": "требование изменить запись", "MARKUP": "служебная разметка"}


def tr(value, table):
    """Jinja filter: {{ code | tr(L.TABLE) }}."""
    return table.get(value, value) if value is not None else "—"


def op(value):
    if value and value.startswith("REFUSED:"):
        return "отказ: " + value.split(":", 1)[1]
    return tr(value, OPERATION)


LABELS = dict(ITEM_TYPE=ITEM_TYPE, RESULT_CODE=RESULT_CODE, TEST_STEP=TEST_STEP, SYMPTOM=SYMPTOM, ROLE=ROLE, RESULT=RESULT, SOURCE=SOURCE,
              CONFIDENCE=CONFIDENCE, REF_KIND=REF_KIND, OUTCOME=OUTCOME, OUTCOME_SHORT=OUTCOME_SHORT, CALL_STATUS=CALL_STATUS,
              DECISION=DECISION, STAGE=STAGE, ERRORS=ERRORS, STATUS=PRODUCT_STATUS_RU, FINDING=FINDING_OUTCOMES,
              NOTE_MARK=NOTE_MARK)
