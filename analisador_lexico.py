import re

palavras_reservadas = [
    '_startwave', '_endwave', '_istrue', '_isfalse', '_catch', '_splash',
    '_int', '_float', '_bool', '_sailing', '_tide', '_true', '_false'
]

operadores_aritmeticos = ['+', '-', '*', '/']
operadores_logicos = ['~', '|', '@']
operadores_relacionais = ['?', '<', '>', '[', ']', '!']
agrupadores = ['(', ')', '{', '}']
delimitadores = [',', ';']
atribuidor = ['=']

simbolos_especiais = (
    operadores_aritmeticos +
    operadores_logicos +
    operadores_relacionais +
    agrupadores +
    delimitadores +
    atribuidor
)

regex_patterns = {
    'float': r'^[+-]?[0-9]+\.[0-9]+$',
    'int': r'^[+-]?[0-9]+$',
    'id': r'^[a-zA-Z][a-zA-Z0-9]*$',
    'string': r'^"[^"]*"$'
}

def classificar_token(token):
    if token in palavras_reservadas:
        return token
    elif token in simbolos_especiais:
        return token
    elif re.match(regex_patterns['float'], token):
        return 'float'
    elif re.match(regex_patterns['int'], token):
        return 'int'
    elif re.match(regex_patterns['string'], token):
        return 'str'
    elif re.match(regex_patterns['id'], token):
        return 'id'
    else:
        return 'ERRO'

def tokenizar_codigo(codigo):
    token_padrao = r'("[^"]*"|\d+\.\d+|\w+|\S)'
    return re.findall(token_padrao, codigo)

def analise_lexica(nome_arquivo):
    with open(nome_arquivo, 'r', encoding='utf-8') as f:
        codigo = f.read()

    tokens = []
    for lexema in tokenizar_codigo(codigo):
        token = classificar_token(lexema)

        if token == 'ERRO':
            raise Exception(f"Erro léxico: símbolo inválido '{lexema}'")

        tokens.append((token, lexema))

    tokens.append(('$', '$'))  # EOF obrigatório em LR

    return tokens