import sqlite3

NOME_BANCO = "cadastro.db"

def criar_banco() -> bool:
    try:
        with sqlite3.connect(NOME_BANCO) as db:
            cursor = db.cursor()
            cursor.execute("CREATE TABLE IF NOT EXISTS pessoas (cod INTEGER PRIMARY KEY AUTOINCREMENT, nome TEXT NOT NULL, altura REAL NOT NULL);")
            return True
        
    except sqlite3.Error as erro:
        print(f"Falha na criação do banco: {erro}")
        return False

def cadastrar_pessoa() -> bool:
    print("\n === NOVO CADASTRO DE PESSOA ===")

    # Leitura e validação dos dados
    val_nome = input("Nome: ").strip()
    if not val_nome:
        print("[ERRO] O nome é um campo obrigatório!")
        return False

    val_altura = input("Altura (metros): ").strip().replace(",", ".")
    if not val_altura:
        print("[ERRO] A altura é um campo obrigatório!")
        return False

    try:
        altura = float(val_altura)
        if altura <= 0.20 or altura > 3.0:
            print("[ERRO] Valor incoerente para altura")
            return False
    except ValueError:
        print("[ERRO] A altura precisa ser um número.")
        return False

    try:
        with sqlite3.connect(NOME_BANCO) as db:
            cursor = db.cursor()
            cursor.execute("INSERT INTO pessoas (nome, altura) VALUES (?, ?)", (val_nome, val_altura))
            print(f"Cadastro de {val_nome} realizado com sucesso.")
            return True

    except sqlite3.Error as erro:
        print(f"[ERRO] Falha no cadastro do banco: {erro}")
        return False

def listar_pessoas() -> bool:
    try:
        print("\n --- LISTAGEM DE PESSOAS ---")
        with sqlite3.connect(NOME_BANCO) as db:
            cursor = db.cursor()
            cursor.execute("SELECT cod, nome, altura FROM pessoas ORDER BY nome;")
            primeiro = cursor.fetchone()
            if not primeiro:
                print("[AVISO] Nenhuma pessoa cadastrada.")
                return True

            print(f"\n" + "=" * 45)
            print(f"{'CÓD':<6} {'NOME':<28} {'ALTURA':>8}")
            print(f"-" * 45)

            vcod, vnome, valtura = primeiro
            print(f"{vcod:<6} {vnome:<28} {valtura:>8}m")

            for vcod, vnome, valtura in cursor:
                print(f"{vcod:<6} {vnome:<28} {valtura:>8}m")

            print(f"=" * 45)

            return True
    
    except sqlite3.Error as erro:
        print(f"[ERRO] Falha ao acessar o banco: {erro}")
        return False

def atualizar_pessoa() -> bool:
    print("\n --- ATUALIZAÇÃO DE PESSOA ---")

    # Reaproveita a listagem para o usuário ver os códigos
    if not listar_pessoas():
        return False

    cod_atualizar = input("\nDigite o código da pessoa que deseja atualizar: ").strip()
    if not cod_atualizar.isdigit():
        print("[ERRO] Código inválido!")
        return False

    cod_int = int(cod_atualizar)

    try:
        with sqlite3.connect(NOME_BANCO) as db:
            cursor = db.cursor()

            # 1. Busca os dados atuais para confirmar se o código existe
            cursor.execute("SELECT nome, altura FROM pessoas WHERE cod = ?", (cod_int,))
            registro = cursor.fetchone()

            if not registro:
                print(f"[AVISO] Nenhuma pessoa encontrada com o código {cod_int}.")
                return False

            nome_atual, altura_atual = registro
            print("\nDeixe em branco e aperte Enter para manter o valor atual.")

            # 2. Lê e valida o novo nome
            novo_nome = input(f"Novo nome [{nome_atual}]: ").strip()
            if not novo_nome:
                novo_nome = nome_atual

            # 3. Lê e valida a nova altura
            val_altura = input(f"Nova altura [{altura_atual:.2f}]: ").strip().replace(",", ".")
            if not val_altura:
                nova_altura = altura_atual
            else:
                try:
                    nova_altura = float(val_altura)
                    if nova_altura <= 0.20 or nova_altura > 3.0:
                        print("[ERRO] Valor incoerente para altura.")
                        return False
                except ValueError:
                    print("[ERRO] A altura precisa ser um número.")
                    return False

            # 4. Executa o UPDATE no banco
            cursor.execute(
                "UPDATE pessoas SET nome = ?, altura = ? WHERE cod = ?",
                (novo_nome, nova_altura, cod_int)
            )
            print(f"[INFO] Cadastro de '{novo_nome}' atualizado com sucesso.")
            return True

    except sqlite3.Error as erro:
        print(f"[ERRO] Falha ao atualizar o banco: {erro}")
        return False

def excluir_pessoa() -> bool:

    print("\n --- EXCLUSÃO DE PESSOA ---")

    try:
        with sqlite3.connect(NOME_BANCO) as db:
            cursor = db.cursor()
            cursor.execute("SELECT cod, nome, altura FROM pessoas ORDER BY nome;")
            primeiro = cursor.fetchone()
            if not primeiro:
                print("[AVISO] Nenhuma pessoa cadastrada.")
                return True

            print("\n" + "=" * 45)
            print(f"{'CÓD':<6} {'NOME':<28} {'ALTURA':>8}")
            print("-" * 45)

            vcod, vnome, valtura = primeiro
            print(f"{vcod:<6} {vnome:<28} {valtura:>8}m")

            for vcod, vnome, valtura in cursor:
                print(f"{vcod:<6} {vnome:<28} {valtura:>8}m")

            print("=" * 45)

            cod_excluir = input("Digite o código da pessoa que deseja excluir: ").strip()
            if not cod_excluir.isdigit():
                print("[ERRO] Código inválido!")
                return False

            # Busca o nome antes de excluir para confirmar e validar se o código existe
            cursor.execute("SELECT nome FROM pessoas WHERE cod = ?", (cod_excluir,))
            pessoa = cursor.fetchone()

            if not pessoa:
                print(f"[AVISO] Nenhuma pessoa encontrada com o código {cod_excluir}.")
                return True

            nome_pessoa = pessoa[0]
            confirmacao = input(f"Tem certeza que deseja excluir '{nome_pessoa}' (Cód: {cod_excluir})? [S/N]: ").strip().upper()

            if confirmacao != "S":
                print("[INFO] Operação cancelada pelo usuário.")
                return True

            cursor.execute("DELETE FROM pessoas WHERE cod = ?", (cod_excluir,))
            print(f"[INFO] Pessoa '{nome_pessoa}' (código {cod_excluir}) excluída com sucesso.")
            return True

    except sqlite3.Error as erro:
        print(f"[ERRO] Falha ao acessar o banco: {erro}")
        return False

def buscar_pessoa_por_nome() -> bool:

    print("\n --- BUSCA DE PESSOA POR NOME ---")

    termo = input("Digite o nome (ou parte dele) para buscar: ").strip()

    if not termo:
        print("[AVISO] O termo de busca é obrigatório!")
        return False
    
    try:
        with sqlite3.connect(NOME_BANCO) as db:
            cursor = db.cursor()
            cursor.execute("SELECT cod, nome, altura FROM pessoas WHERE nome LIKE ? ORDER BY nome", (f"%{termo}%",))
            
            primeiro = cursor.fetchone()
            if not primeiro:
                print(f"[AVISO] Nenhuma pessoa cadastrada com '{termo}'.")
                return True

            print(f"\n" + "=" * 45)
            print(f"{'CÓD':<6} {'NOME':<28} {'ALTURA':>8}")
            print(f"-" * 45)

            vcod, vnome, valtura = primeiro
            print(f"{vcod:<6} {vnome:<28} {valtura:>8}m")

            for vcod, vnome, valtura in cursor:
                print(f"{vcod:<6} {vnome:<28} {valtura:>8}m")

            print(f"=" * 45)

            return True

    except sqlite3.Error as e:
        print(f"Algo deu errado no banco de dados {e}")
        return False