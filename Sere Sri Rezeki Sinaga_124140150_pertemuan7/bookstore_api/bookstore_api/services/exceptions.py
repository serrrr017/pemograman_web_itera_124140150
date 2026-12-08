class BusinessRuleError(Exception):
    """Dilempar service layer saat aturan bisnis dilanggar.

    Views menerjemahkannya menjadi respons HTTP 400 dengan format
    {'errors': {field: [pesan]}}.
    """

    def __init__(self, field: str, message: str):
        super().__init__(message)
        self.field = field
        self.message = message

    @property
    def errors(self) -> dict:
        return {self.field: [self.message]}
