INT = 'int'
FLOAT = 'float'
BOOL = 'bool'

def tipos_compativeis(t1, t2):
    if t1 == t2:
        return t1
    if INT in (t1, t2) and FLOAT in (t1, t2):
        return FLOAT
    raise Exception(f"Tipos incompatíveis: {t1} e {t2}")