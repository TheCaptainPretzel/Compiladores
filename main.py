from analisador_lexico import analise_lexica
from sintatico import analisar, carregar_dados
from semantico.analisador import AnalisadorSemantico
from semantico.visitor import SemanticVisitor
from tac import TACGenerator

def print_tac(code):
    print("\nCÓDIGO DE TRÊS ENDEREÇOS (TAC):\n")
    for instr in code:
        op, a, b, c = instr

        if op == "LABEL":
            print(f"{c}:")
        elif op == "GOTO":
            print(f"    goto {c}")
        elif op == "IF_FALSE":
            print(f"    ifFalse {a} goto {c}")
        elif op == "ASSIGN":
            print(f"    {c} = {a}")
        elif op in ("ADD", "SUB", "MUL", "DIV",
                    "GT", "LT", "GE", "LE", "EQ", "NE"):
            print(f"    {c} = {a} {op.lower()} {b}")
        elif op == "NOT":
            print(f"    {c} = ~{a}")
        elif op == "PRINT":
            print(f"    print {a}")
        elif op == "PRINT_STR":
            print(f'    print "{a}"')
        elif op == "READ":
            print(f"    read {c}")
def print_ast(node, nivel=0):
    prefix = '  ' * nivel

    # None
    if node is None:
        print(prefix + 'None')
        return

    # Tipos primitivos
    if isinstance(node, (str, int, float, bool)):
        print(prefix + repr(node))
        return

    # Listas
    if isinstance(node, list):
        print(prefix + 'LISTA')
        for item in node:
            print_ast(item, nivel + 1)
        return

    # Se não tem __dict__, é algo que não devemos expandir
    if not hasattr(node, '__dict__'):
        print(prefix + str(node))
        return

    # Nó AST
    print(prefix + node.__class__.__name__)

    for attr, value in vars(node).items():
        print(prefix + f'  {attr}:')
        print_ast(value, nivel + 2)
def main():
    nome_arquivo = input("Arquivo fonte: ")
    tokens = analise_lexica(nome_arquivo)

    tabela, gramatica = carregar_dados()
    semantico = AnalisadorSemantico()

    #analisar(tokens, tabela, gramatica, semantico)
    ast = analisar(tokens, tabela, gramatica, semantico)
    visitor = SemanticVisitor()
    visitor.visit(ast)
    #tabela.pop_scope()
    print("\nAST GERADA:\n")
    print_ast(ast)
    tac = TACGenerator()
    tac.visit(ast)

    # 3️⃣ Print do código de 3 endereços
    print_tac(tac.code)

if __name__ == "__main__":
    main()
    
    