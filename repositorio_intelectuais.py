import mysql.connector
from mysql.connector import Error


CONFIG_BANCO = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "123321",
    "database": "repositorio_intelectuais",
}


def conectar():
    try:
        return mysql.connector.connect(**CONFIG_BANCO)
    except Error as erro:
        print(f"\nNão foi possível conectar ao banco de dados: {erro}")
        return None


def pausar():
    input("\nPressione Enter para continuar...")


def pesquisar_intelectual(conn):
    nome = input("\nDigite o nome (ou parte do nome) do intelectual: ").strip()
    sql = """
        SELECT i.id, i.nome, a.nome AS area, i.dificuldades,
               GROUP_CONCAT(DISTINCT g.nome ORDER BY g.nome SEPARATOR ', ') AS grupos
        FROM intelectuais i
        INNER JOIN areas a ON a.id = i.area_id
        LEFT JOIN intelectual_grupo ig ON ig.intelectual_id = i.id
        LEFT JOIN grupos g ON g.id = ig.grupo_id
        WHERE i.nome LIKE %s
        GROUP BY i.id, i.nome, a.nome, i.dificuldades
        ORDER BY i.nome
    """
    cursor = conn.cursor(dictionary=True)
    cursor.execute(sql, (f"%{nome}%",))
    resultados = cursor.fetchall()
    cursor.close()

    if not resultados:
        print("\nNenhum intelectual encontrado.")
        return

    for pessoa in resultados:
        print("\n" + "-" * 65)
        print(f"ID: {pessoa['id']}")
        print(f"Nome: {pessoa['nome']}")
        print(f"Área: {pessoa['area']}")
        print(f"Dificuldades: {pessoa['dificuldades'] or 'Não informado'}")
        print(f"Grupo(s): {pessoa['grupos'] or 'Não informado'}")
    print("-" * 65)


def listar_todos(conn):
    sql = """
        SELECT i.id, i.nome, a.nome AS area
        FROM intelectuais i
        INNER JOIN areas a ON a.id = i.area_id
        ORDER BY i.nome
    """
    cursor = conn.cursor(dictionary=True)
    cursor.execute(sql)
    resultados = cursor.fetchall()
    cursor.close()

    if not resultados:
        print("\nNão há intelectuais cadastrados.")
        return

    print("\nLISTA DE INTELECTUAIS")
    for pessoa in resultados:
        print(f"{pessoa['id']} - {pessoa['nome']} | Área: {pessoa['area']}")


def filtrar_grupo(conn):
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, nome FROM grupos ORDER BY nome")
    grupos = cursor.fetchall()
    cursor.close()

    if not grupos:
        print("\nNão há grupos cadastrados.")
        return

    print("\nGRUPOS DISPONÍVEIS")
    for grupo in grupos:
        print(f"{grupo['id']} - {grupo['nome']}")

    escolha = input("\nDigite o nome (ou parte do nome) do grupo: ").strip()
    sql = """
        SELECT DISTINCT i.id, i.nome, a.nome AS area
        FROM intelectuais i
        INNER JOIN areas a ON a.id = i.area_id
        INNER JOIN intelectual_grupo ig ON ig.intelectual_id = i.id
        INNER JOIN grupos g ON g.id = ig.grupo_id
        WHERE g.nome LIKE %s
        ORDER BY i.nome
    """
    cursor = conn.cursor(dictionary=True)
    cursor.execute(sql, (f"%{escolha}%",))
    resultados = cursor.fetchall()
    cursor.close()

    if not resultados:
        print("\nNenhum intelectual encontrado nesse grupo.")
        return

    print("\nINTELECTUAIS ENCONTRADOS")
    for pessoa in resultados:
        print(f"{pessoa['id']} - {pessoa['nome']} | Área: {pessoa['area']}")



def filtrar_area(conn):
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, nome FROM areas ORDER BY nome")
    areas = cursor.fetchall()
    cursor.close()

    if not areas:
        print("\nNão há áreas cadastradas.")
        return

    print("\nÁREAS DISPONÍVEIS")
    for area in areas:
        print(f"{area['id']} - {area['nome']}")

    escolha = input("\nDigite o número ou nome da área: ").strip()

    sql = """
        SELECT i.id, i.nome, a.nome AS area
        FROM intelectuais i
        INNER JOIN areas a ON a.id = i.area_id
        WHERE a.id = %s
        ORDER BY i.nome
    """

    cursor = conn.cursor(dictionary=True)

    if escolha.isdigit():
        cursor.execute(sql, (int(escolha),))
    else:
        sql = """
            SELECT i.id, i.nome, a.nome AS area
            FROM intelectuais i
            INNER JOIN areas a ON a.id = i.area_id
            WHERE a.nome LIKE %s
            ORDER BY i.nome
        """
        cursor.execute(sql, (f"%{escolha}%",))

    resultados = cursor.fetchall()
    cursor.close()

    if not resultados:
        print("\nNenhum intelectual encontrado nessa área.")
        return

    print("\nINTELECTUAIS ENCONTRADOS")
    for pessoa in resultados:
        print(f"{pessoa['id']} - {pessoa['nome']} | Área: {pessoa['area']}")


def visualizar_obras(conn):
    nome = input("\nDigite o nome (ou parte do nome) do intelectual: ").strip()
    sql = """
        SELECT i.nome AS intelectual, o.titulo, o.decada, o.link
        FROM intelectuais i
        INNER JOIN obras o ON o.intelectual_id = i.id
        WHERE i.nome LIKE %s
        ORDER BY i.nome, o.titulo
    """
    cursor = conn.cursor(dictionary=True)
    cursor.execute(sql, (f"%{nome}%",))
    resultados = cursor.fetchall()
    cursor.close()

    if not resultados:
        print("\nNenhuma obra encontrada para esse intelectual.")
        return

    for obra in resultados:
        print("\n" + "-" * 65)
        print(f"Intelectual: {obra['intelectual']}")
        print(f"Obra: {obra['titulo']}")
        print(f"Década: {obra['decada'] or 'Não informada'}")
        print(f"Link: {obra['link'] or 'Não disponível'}")
    print("-" * 65)


def cadastrar_intelectual(conn):
    nome = input("\nNome do intelectual: ").strip()
    if not nome:
        print("O nome não pode ficar vazio.")
        return

    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, nome FROM areas ORDER BY nome")
    areas = cursor.fetchall()
    cursor.close()

    if not areas:
        print("\nNão existem áreas cadastradas no banco de dados.")
        return

    print("\nÁREAS DISPONÍVEIS")
    for area in areas:
        print(f"{area['id']} - {area['nome']}")

    try:
        area_id = int(input("\nDigite o ID da área: "))
    except ValueError:
        print("ID inválido.")
        return

    if area_id not in {area['id'] for area in areas}:
        print("Área não encontrada.")
        return

    dificuldades = input("Dificuldades enfrentadas (ou Enter para deixar em branco): ").strip() or None

    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO intelectuais (nome, area_id, dificuldades) VALUES (%s, %s, %s)",
            (nome, area_id, dificuldades),
        )
        conn.commit()
        print("\nIntelectual cadastrado com sucesso!")
    except Error as erro:
        conn.rollback()
        print(f"\nErro ao cadastrar intelectual: {erro}")
    finally:
        cursor.close()


def menu():
    conn = conectar()
    if conn is None:
        pausar()
        return

    try:
        while True:
            print("\n========== REPOSITÓRIO DE INTELECTUAIS ==========")
            print("1 - Pesquisar intelectual")
            print("2 - Listar todos os intelectuais")
            print("3 - Filtrar por grupo")
            print("4 - Filtrar por área")
            print("5 - Visualizar obras")
            print("6 - Cadastrar intelectual")
            print("0 - Sair")
            opcao = input("\nEscolha uma opção: ").strip()

            try:
                if opcao == "1":
                    pesquisar_intelectual(conn)
                elif opcao == "2":
                    listar_todos(conn)
                elif opcao == "3":
                    filtrar_grupo(conn)
                elif opcao == "4":
                    filtrar_area(conn)
                elif opcao == "5":
                    visualizar_obras(conn)
                elif opcao == "6":
                    cadastrar_intelectual(conn)
                elif opcao == "0":
                    print("\nEncerrando o programa...")
                    break
                else:
                    print("\nOpção inválida. Tente novamente.")
            except Error as erro:
                print(f"\nErro ao executar a operação: {erro}")

            if opcao != "0":
                pausar()
    finally:
        if conn.is_connected():
            conn.close()


if __name__ == "__main__":
    menu()
