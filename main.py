from analisador_lexico import analise_lexica
from sintatico import analisar, carregar_dados
from semantico.analisador import AnalisadorSemantico

def main():
    nome_arquivo = input("Arquivo fonte: ")
    tokens = analise_lexica(nome_arquivo)

    tabela, gramatica = carregar_dados()
    semantico = AnalisadorSemantico()

    analisar(tokens, tabela, gramatica, semantico)

if __name__ == "__main__":
    main()