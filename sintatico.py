import pandas as pd
import webbrowser
import os
from semantico.tipos import *
from semantico.ast import *

# --- ARQUIVOS DE ENTRADA ---
ARQUIVO_TABELA_SLR = 'tabela.xlsx' 
ARQUIVO_GRAMATICA = 'gramatica.txt'
pilha_semantica = []
valores = []

def carregar_dados():

    try:
      
        tabela_bruta = pd.read_excel(ARQUIVO_TABELA_SLR, header=1)
        tabela_bruta.rename(columns={tabela_bruta.columns[0]: "Estado"}, inplace=True)
        tabela_bruta.set_index("Estado", inplace=True)

        idx_divisao = tabela_bruta.columns.get_loc("PROGRAMA'")

        tabela_acao = tabela_bruta.iloc[:, :idx_divisao]
        tabela_desvio = tabela_bruta.iloc[:, idx_divisao:]

        col_acao = pd.MultiIndex.from_product([["AÇÃO"], tabela_acao.columns])
        col_desvio = pd.MultiIndex.from_product([["DESVIO"], tabela_desvio.columns])

        tabela_slr = pd.concat([tabela_acao, tabela_desvio], axis=1)
        tabela_slr.columns = col_acao.append(col_desvio)

        with open(ARQUIVO_GRAMATICA, "r", encoding="utf-8") as f:
            gramatica = [line.strip() for line in f if line.strip()]

        print(f"Tabela carregada com sucesso! ({len(tabela_slr)} estados)")
        return tabela_slr, gramatica

    except FileNotFoundError as e:
        print(f"Arquivo não encontrado: '{e.filename}'")
        return None, None
    except Exception as e:
        print(f"Erro ao carregar dados: {e}")
        return None, None


def analisar(tokens_entrada, tabela_slr, gramatica, semantico):
    historico_passos = []
    pilha = [0]

    # tokens agora são (token, lexema)
    entrada = tokens_entrada + [('$', '$')]

    houve_erro = False
    SIMBOLOS_SINCRONIZACAO = {';', ')', '}', '_endwave', '$'}

    print("=== DEBUG INICIADO ===")
    print(f"Tokens de entrada: {entrada}")
    print("=" * 50)

    passos = 0
    LIMITE_PASSOS = 400
    ast_final = None
    while entrada and (entrada[0][0] != '$' or len(pilha) > 1):
        passos += 1
        if passos >= LIMITE_PASSOS:
            print("ERRO: Loop infinito detectado.")
            break

        estado_atual = int(pilha[-1])
        #Tentando consertar essa merda de tokem
        #item = entrada[0]
        token_atual, lexema_atual = entrada[0]
        '''if isinstance(item, tuple):
            token_atual = item[0]
            lexema_atual = item[1] if len(item) > 1 else item[0]
        else:
            token_atual = item
            lexema_atual = item'''
            

        try:
            acao = tabela_slr.loc[estado_atual, ('AÇÃO', token_atual)]
            if pd.isna(acao):
                acao = 'erro'
        except:
            acao = 'erro'

        print(f"PASSO {passos}:")
        print(f"  Pilha: {pilha}")
        print(f"  Próximo símbolo: '{token_atual}'")
        print(f"  Ação encontrada: {acao}")

        passo_atual = {
            'Pilha': str(pilha),
            'Entrada': str(entrada),
            'Ação': str(acao)
        }

        if str(acao).startswith('E'):
            print(f"  → SHIFT para estado {acao[1:]}")
            historico_passos.append(passo_atual)
            novo_estado = int(acao[1:])
            pilha.append(token_atual)
            pilha.append(novo_estado)
            valores.append(lexema_atual)
            #versao antiga sem ast
            '''if token_atual == 'id':
                pilha_semantica.append(lexema_atual)

            elif token_atual in ('_int', '_float', '_str'):
                pilha_semantica.append(lexema_atual)
            elif token_atual in ('int', 'float'):
                pilha_semantica.append(token_atual)
            
            elif token_atual in ('_true', '_false'):
                pilha_semantica.append(BOOL)'''
            if token_atual == 'id':
                pilha_semantica.append(lexema_atual)  # ASTNode para variável
            elif token_atual in ('_int', '_float', '_bool'):
                pilha_semantica.append({'_int': INT, '_float': FLOAT, '_bool': BOOL}[token_atual]) # tipo declarado
            elif token_atual == 'int':
                pilha_semantica.append(Num(int(lexema_atual), INT))
            elif token_atual == 'float':
                pilha_semantica.append(Num(float(lexema_atual), FLOAT))
            elif token_atual in ('_true', '_false'):
                pilha_semantica.append(Bool(token_atual == '_true'))
            else:
                pilha_semantica.append(None)
            #essa versao ta quebrada
            '''if token_atual == 'id':
    # guarda o nome do identificador
                pilha_semantica.append(lexema_atual)

            elif token_atual in ('_int', '_float', '_str'):
                # para literais, guarda o valor real
                pilha_semantica.append(lexema_atual)

            elif token_atual in ('int', 'float', '_bool'):
                # para tipos, guarda o próprio token (_int/_float/_bool)
                pilha_semantica.append(token_atual)

            elif token_atual in ('_true', '_false'):
                # para booleanos, guarda um objeto literal BoolLiteral
                pilha_semantica.append(lexema_atual == '_true')
            else:
                pilha_semantica.append(None)'''
            entrada.pop(0)
            

        elif str(acao).startswith('R'):
            print(f"  → REDUÇÃO pela regra {acao[1:]}")
            historico_passos.append(passo_atual)

            num_regra = int(acao[1:])
            regra = gramatica[num_regra]
            lado_esquerdo, lado_direito = [p.strip() for p in regra.split('->')]

            print(f"  Regra: {lado_esquerdo} -> {lado_direito}")

            # quantidade de símbolos do lado direito
            simbolos_rhs = lado_direito.split() if lado_direito else []
            num_simbolos_rhs = len(simbolos_rhs)

            # =========================
            # COLETA SEMÂNTICA CORRETA
            # =========================
            valores_reducao = []

            for _ in range(num_simbolos_rhs):
                if pilha_semantica:
                    valores_reducao.insert(0, pilha_semantica.pop())
                else:
                    valores_reducao.insert(0, None)

            # executa semântico
            resultado = semantico.executar(
                lado_esquerdo,
                lado_direito,
                valores_reducao
            )
          
          
            # empilha resultado semântico
            pilha_semantica.append(resultado)
            ast_final = resultado
            # =========================
            # REDUÇÃO SINTÁTICA
            # =========================
            print(f"  Removendo {num_simbolos_rhs * 2} elementos da pilha")
            for _ in range(num_simbolos_rhs * 2):
                if pilha:
                    pilha.pop()

            estado_anterior = int(pilha[-1])
            pilha.append(lado_esquerdo)

            estado_goto = tabela_slr.loc[estado_anterior, ('DESVIO', lado_esquerdo)]
            print(f"  GOTO[{estado_anterior}, {lado_esquerdo}] = {estado_goto}")
            pilha.append(int(estado_goto))

        elif acao == 'erro':
            houve_erro = True
            print(f"  → ERRO ENCONTRADO!")
            passo_atual['Ação'] = f"Erro: Símbolo '{token_atual}' inesperado. Modo Pânico ativado."
            historico_passos.append(passo_atual)

            token_descartado = entrada.pop(0)
            print(f"  Descartando token: '{token_descartado}'")
            historico_passos.append({
                'Pilha': str(pilha),
                'Entrada': str(entrada),
                'Ação': f"Pânico: Descartando '{token_descartado}'"
            })

            while entrada and entrada[0] not in SIMBOLOS_SINCRONIZACAO:
                token_descartado = entrada.pop(0)
                print(f"  Descartando token em pânico: '{token_descartado}'")
                historico_passos.append({
                    'Pilha': str(pilha),
                    'Entrada': str(entrada),
                    'Ação': f"Pânico: Descartando '{token_descartado}'"
                })

            if not entrada:
                break

        elif acao == 'acc':
            print("  → ACEITAÇÃO!")
            historico_passos.append(passo_atual)
            return ast_final
            

        #print(f"  Pilha após operação: {pilha}")
        #print(f"  Entrada restante: {entrada}")
        print("-" * 40)
        

    tabela_final = pd.DataFrame(historico_passos)
    html_tabela = tabela_final.to_html(index=False, justify='left', border=1)
    html_completo = f"""
    <html><head><title>Análise Sintática</title><style>
    body {{ font-family: sans-serif; margin: 2em; }} h1, h3 {{ text-align: center; }}
    table {{ border-collapse: collapse; width: 100%; margin-top: 20px; }}
    th, td {{ border: 1px solid #ccc; text-align: left; padding: 8px; }}
    thead {{ background-color: #007bff; color: white; }} tr:nth-child(even) {{ background-color: #f2f2f2; }}
    </style></head><body>
    <h1>Relatório da Análise Sintática</h1><h3>Sentença: {' '.join(tokens_entrada)}</h3>{html_tabela}
    </body></html>"""

    nome_arquivo_html = 'analise_sintatica.html'
    with open(nome_arquivo_html, 'w', encoding='utf-8') as f:
        f.write(html_completo)
    webbrowser.open('file://' + os.path.abspath(nome_arquivo_html))

    if acao == 'acc' and not houve_erro:
        print("\nAnálise concluída! Sentença aceita.")
    else:
        print("\nAnálise concluída. Foram encontrados erros sintáticos.")
    print("Relatório aberto no navegador.")


