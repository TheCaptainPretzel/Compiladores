from semantico.tabela_simbolos import TabelaSimbolos
from semantico.tipos import *

class AnalisadorSemantico:
    def __init__(self):
        self.tabela = TabelaSimbolos()
        self.tabela.push_scope()
   

    def executar(self, lhs, rhs, valores):
        print(f"[SEMÂNTICO] {lhs} <- {valores}")

        if lhs == 'DECLARACAO':
            tipo = valores[0]        # INT / FLOAT / BOOL
            nome = valores[1]
            

            self.tabela.declare(nome, tipo)
            if len(valores) >= 4:
                tipo_expr = valores[3]
                tipos_compativeis(tipo, tipo_expr)
           


            return None
        elif lhs == 'TIPO':
            token = valores[0]

            if token == '_int':
                return INT
            elif token == '_float':
                return FLOAT
            else:
                return BOOL
        elif lhs == 'ATRIBUICAO':
            nome = valores[0]
            tipo_expr = valores[2]

            simbolo = self.tabela.lookup(nome)
            if not simbolo:
                raise Exception(f"Variável '{nome}' não declarada")
                

            tipos_compativeis(simbolo.type, tipo_expr)
            return simbolo.type
            #parte que ta quebrando
            #return None
        elif lhs == 'EXPRESSAO':
            if len(valores) == 3:
                t1 = valores[0]
                t2 = valores[2]
                return tipos_compativeis(t1, t2)
            return valores[0]
        elif lhs in ('ESTRUTURA_DECISAO', 'ESTRUTURA_REPETICAO'):
            if valores[2] != BOOL:
                raise Exception("Condição deve ser booleana")
            self.tabela.push_scope()

        elif lhs == 'PROGRAMA':
            self.tabela.pop_scope()
        elif lhs == 'NUMERO':
            token = valores[0]

            if token == 'int':
                return INT
            elif token == 'float':
                return FLOAT
        elif lhs == 'FATOR':
            valor = valores[0]

            # FATOR -> id
            '''if isinstance(valor, str):
                simbolo = self.tabela.lookup(valor)
                if not simbolo:
                    raise Exception(f"Variável '{valor}' não declarada")
                return simbolo.type

            # FATOR -> numero | booleano | (expressao)'''
            return valor
        elif lhs == 'EXPRESSAO' and rhs == 'FATOR':
            return valores[0]
        elif lhs == 'TERMO' and rhs == '( EXPRESSAO )':
            return valores[1]   # EXPRESSAO
        elif lhs == 'FATOR' and rhs == 'TERMO':
            return valores[0]
        elif lhs == 'TERMO':
            valor = valores[0]

            if isinstance(valor, str) and self.tabela.lookup(valor):
                simbolo = self.tabela.lookup(valor)
                if not simbolo:
                    raise Exception(f"Variável '{valor}' não declarada")
                return simbolo.type

            return valor
        elif lhs == 'BOOLEANO':
            #token = valores[0]
            #if token == '_true' or token == '_false':
            return BOOL
        elif lhs == 'CONDICAO':
           
            # CONDICAO -> BOOLEANO
            if len(valores) == 1:
                if valores[0] != BOOL:
                    raise Exception("Condição inválida")
                return BOOL

            # CONDICAO -> ~ EXPRESSAO
            if len(valores) == 2:
                if valores[1] != BOOL:
                    raise Exception("Operador '~' exige booleano")
                return BOOL

            # CONDICAO -> EXPRESSAO op EXPRESSAO
            if len(valores) == 3:
                t1 = valores[0]
                t2 = valores[2]
                tipos_compativeis(t1, t2)
                return BOOL
      
        else:
            if valores:
                return valores[0]
            return None