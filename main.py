"""
MAIN MODULE - EQUIPMENT CHECKLIST SYSTEM
This script manages the command-line user interface (CLI) for the inspection system.
It handles inspector authentication, checklist entry and inspection reports.
"""
import database # Module responsible for the database connection and data persistence
import operacoes # Module containing the business rules and system logic


equipamentos_validos = ["RTG-01", "RTG-02", "RTG-03", "RTG-04", "RTG-05", "RTG-06", "RTG-07", "RTG-08", "RS-01", "RS-02", "RS-03", "RS-04"]


def pausar():
    """
    Pauses the terminal screen.
    Waits for user input before moving on to the next screen.
    """
    
    input("\nPress ENTER to continue...")




def exibir_menu():
    """
    Displays the main options menu in the terminal.
    Shows the commands available to the user.
    """
    print("=" * 50)
    print(" EQUIPMENT CHECKLIST")
    print("=" *50)
    print("1. Register new inspection")
    print("2. List inspections")
    print("0. Exit")
    print("=" *50)


    

def fazer_tela_login():
    """
    Manages the login screen for the maintenance inspector.

    Allows up to 3 login attempts. If the credentials match a registered inspector, returns that inspector's data; otherwise, access is blocked.
    Returns:
        dict: The inspector's data if login succeeds.
        None: If access is denied after 3 failed attempts.
    """
    tentativas = 0

    while tentativas < 3:
        print("\n--- LOGIN ---")
        # Read the input, trimming leading/trailing whitespace with .strip()
        nome = input("Name: ").strip()
        matricula = input("Registration number: ").strip()

        # Validate the credentials through the operations module
        inspetor = operacoes.fazer_login(nome, matricula)


        if inspetor:
            print(f"\nWelcome, {nome}!")
            return inspetor  # Return the authenticated user and exit the function
        else:
            tentativas +=1
            print(f"\nIncorrect name or registration number. Attempt {tentativas} of 3.")

    print("\nAccess denied. Too many failed attempts.")
    return None




def tela_registrar_inspecao(inspetor_logado): 
    """Manages the flow for filling in and saving a new technical inspection.
    
         Goes through each item configured in the operations checklist, asks for its status (OK/Issue) and requires a note whenever a problem is reported.
    
         Parameters:
         inspetor_logado (dict): Data of the inspector performing the inspection"""  
    print("\n--- REGISTER NEW INSPECTION ---")

    # Collect basic machine information
    tipo_maquina = input("Machine type (RTG / RS): ").strip()

    numero_equipamento = input("Equipment number (e.g. RTG-05): ").strip()
    
    while numero_equipamento not in equipamentos_validos:
        print("Invalid equipment! Please enter a valid number.")
        numero_equipamento = input("Equipment number (e.g. RTG-05): ").strip()

    print("\nNow let's go through each checklist item.")

    # Loop through the checklist items defined in the operations module
    for item in operacoes.itens_checklist:
        print(f"\nItem: {item['nome_item']}")
        resposta = input("Status (OK / Issue): ").strip()
        item["status"] = resposta

        # If there is an issue, require a description of the problem
        if resposta == "Issue":
            item["observacao"] = input("Notes: ").strip()
        else:
            item["observacao"] = ""  # Clear any previous notes

    resultado_final = input("\nFinal result (Released / Blocked): ").strip()

    # Send all collected data to be processed and saved permanently
    id_inspecao = operacoes.registrar_inspecao(
        tipo_maquina,
        numero_equipamento,
        inspetor_logado["nome"],
        resultado_final,
        operacoes.itens_checklist
    )

    print(f"\nInspection registered successfully! (ID {id_inspecao})")



def tela_listar_inspecoes():
    """
    Manages the inspection report and lookup screen.
    Asks for an optional equipment filter. If left blank, the full history of all inspections is shown.
    """
    print("\n--- LIST INSPECTIONS ---")
    numero_equipamento = input("Filter by equipment (leave blank to list all): ").strip()

    # Ternary operator: if the user just presses ENTER, turn the empty string into None
    numero_equipamento = numero_equipamento if numero_equipamento else None

    # Fetch the records through the operations module
    resultados = operacoes.listar_inspecoes(numero_equipamento)

    # Handle the case where the search returns no data
    if not resultados:
        print("\nNo inspections found.")
        return
    
    # Show the total count found, then print the formatted details of each record
    print(f"\n{len(resultados)} inspection(s) found:")
    for inspecao in resultados:
        print("-" * 50)
        print(f"ID: {inspecao['id']}")
        print(f"Machine: {inspecao['tipo_maquina']} - {inspecao['numero_equipamento']}")
        print(f"Inspector: {inspecao['inspetor_manutencao']}")
        print(f"Date: {inspecao['data_hora']}")
        print(f"Result: {inspecao['resultado_final']}")
        print("-" * 50)



def main():
    # 1. Make sure the tables exist (calls the 3 table-creation functions)
    database.criar_tabela()
    database.criar_tabela_itens()
    database.criar_tabela_inspetores()

    # 2. Log in
    inspetor_logado = fazer_tela_login()

    # 3. If login failed, exit the program here
    if inspetor_logado is None:
        return

    # 4. Menu loop
    while True:
        exibir_menu()
        opcao = input("Choose an option: ").strip()

        if opcao == "1":
            tela_registrar_inspecao(inspetor_logado)
        elif opcao =="2":
            tela_listar_inspecoes()
        elif opcao =="0":
            print("\nGoodbye!")
            break
        else:
            print("\nInvalid option.")

        pausar()

if __name__ == "__main__":
    main()
