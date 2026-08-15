from browser import document

question_blocks = document.querySelectorAll('.question-block')
result_title = document.querySelector('.result-title')
result_output = document.getElementById('resultado-final')
vagas_container = document.getElementById('vagas-adicionais-container')
label_quartos = document.getElementById('label-quartos-adicionais')
tipo_inputs = document.querySelectorAll('input[name="tipo-alocacao"]')
current_step = 0


def tipo_atual():
    for item in tipo_inputs:
        if item.checked:
            return item.value
    return None


def is_answered(block):
    inputs = block.querySelectorAll('input, select')

    if not inputs:
        return True

    for item in inputs:
        if item.tagName == 'SELECT':
            if item.value != '':
                return True
        elif item.type == 'radio' and item.checked:
            return True
        elif item.type == 'checkbox' and item.checked:
            return True
        elif item.type == 'number' and item.value.strip() != '':
            return True

    if any(item.type == 'radio' for item in inputs):
        return False

    return True


def formatar_moeda(valor):
    return 'R$ {:.2f}'.format(valor).replace('.', ',')


def calcular_total():
    tipo = tipo_atual()

    if tipo == 'apartamento':
        total = 700
    elif tipo == 'casa':
        total = 900
    elif tipo == 'studio':
        total = 1200
    else:
        return 0

    if tipo in ('apartamento', 'casa'):
        checkbox_quartos = document.getElementById('quartos-adicionais')
        if checkbox_quartos and checkbox_quartos.checked:
            total += 200 if tipo == 'apartamento' else 250

        garagem = document.getElementById('garagem-inclusa')
        if garagem and garagem.checked:
            total += 300

    elif tipo == 'studio':
        garagem = document.getElementById('garagem-inclusa')
        if garagem and garagem.checked:
            vagas = document.getElementById('vagas-adicionais')
            vagas_total = 0
            if vagas and vagas.value.strip() != '':
                vagas_total = int(vagas.value)

            total += 250
            if vagas_total > 2:
                total += (vagas_total - 2) * 60

    criancas = document.getElementById('criancas')
    if criancas and criancas.checked:
        total = total * 0.95

    return total


def atualizar_label_quartos():
    if not label_quartos:
        return

    label_quartos.text = 'custo adicional e mensalidade R$250 a mais'
    if tipo_atual() == 'apartamento':
        label_quartos.text = 'custo adicional e mensalidade R$200 a mais'


def atualizar_visibilidade_vagas():
    if not vagas_container:
        return

    if tipo_atual() == 'studio':
        vagas_container.classList.remove('hidden')
    else:
        vagas_container.classList.add('hidden')
        numero_vagas = document.getElementById('vagas-adicionais')
        if numero_vagas:
            numero_vagas.value = ''


def atualizar_resultado():
    if not result_output:
        return

    if current_step < len(question_blocks):
        result_output.text = ''
        result_output.classList.remove('visible')
        result_output.classList.add('hidden')
        return

    tipo = tipo_atual()
    if not tipo:
        result_output.text = ''
        result_output.classList.remove('visible')
        result_output.classList.add('hidden')
        return

    total = calcular_total()
    parcelas = document.getElementById('parcelas')
    parcelas_total = 2000
    valor_parcela = parcelas_total / int(parcelas.value) if parcelas and parcelas.value != '' else 0

    quartos = 'Sim' if document.getElementById('quartos-adicionais') and document.getElementById('quartos-adicionais').checked else 'Não'
    garagem = 'Sim' if document.getElementById('garagem-inclusa') and document.getElementById('garagem-inclusa').checked else 'Não'
    criancas = 'Sim' if document.getElementById('criancas') and document.getElementById('criancas').checked else 'Não'

    texto = (
        'Tipo de alocação: {tipo}\n'
        'Quartos adicionais: {quartos}\n'
        'Garagem: {garagem}\n'
        'Possui crianças: {criancas}\n'
        'Valor do contrato: {valor_contrato}\n'
        'Valor da parcela: {valor_parcela}\n'
        'Valor final do aluguel: {valor_total}'
    ).format(
        tipo=tipo.title(),
        quartos=quartos,
        garagem=garagem,
        criancas=criancas,
        valor_contrato=formatar_moeda(parcelas_total),
        valor_parcela=formatar_moeda(valor_parcela),
        valor_total=formatar_moeda(total)
    )

    result_output.text = texto
    result_output.classList.remove('hidden')
    result_output.classList.add('visible')
    
    # Expor valores para o JS usar no CSV
    from browser import window
    window.valorAluguel = total
    window.numeroParcelas = int(parcelas.value) if parcelas and parcelas.value != '' else 0
    window.valorContrato = 2000


def on_tipo_change(event):
    global current_step

    if current_step == 0:
        if tipo_atual() == 'studio':
            current_step = 2
        else:
            current_step = 1
        refresh_visibility()


def refresh_visibility():
    global current_step

    if current_step == 1 and tipo_atual() == 'studio':
        current_step = 2

    for index, block in enumerate(question_blocks):
        if tipo_atual() == 'studio' and index == 1:
            block.classList.add('hidden')
            block.classList.remove('inactive')
            block.classList.remove('error')
        elif index < current_step:
            block.classList.add('inactive')
            block.classList.remove('hidden')
            block.classList.remove('error')
        elif index == current_step:
            block.classList.remove('hidden')
            block.classList.remove('inactive')
            block.classList.remove('error')
        else:
            block.classList.add('hidden')
            block.classList.remove('inactive')
            block.classList.remove('error')

    if current_step >= len(question_blocks):
        result_title.classList.add('visible')
        for block in question_blocks:
            block.classList.add('inactive')
    else:
        result_title.classList.remove('visible')

    atualizar_label_quartos()
    atualizar_visibilidade_vagas()
    atualizar_resultado()


def avancar(event):
    global current_step

    block = question_blocks[current_step]

    if not is_answered(block):
        block.classList.add('error')
        return

    block.classList.remove('error')
    block.classList.add('inactive')

    if current_step == 0 and tipo_atual() == 'studio':
        current_step = 2
    elif current_step == 1 and tipo_atual() == 'studio':
        current_step = 2
    elif current_step < len(question_blocks) - 1:
        current_step += 1
    else:
        current_step = len(question_blocks)

    refresh_visibility()


def gerar_estrutura_csv():
    """Gera a estrutura do CSV com aluguel e parcelas do contrato distribuídas"""
    import csv
    
    # Headers dos meses
    headers = ["Més 1", "Més 2", "Més 3", "Més 4", "Més 5", "Més 6", "Més 7", "Més 8", "Més 9", "Més 10", "Més 11", "Més 12"]
    
    # Valor do aluguel mensal
    valor_aluguel = calcular_total()
    linha_aluguel = [formatar_moeda(valor_aluguel)] * 12
    
    # Valor das parcelas do contrato
    parcelas_element = document.getElementById('parcelas')
    num_parcelas = int(parcelas_element.value) if parcelas_element and parcelas_element.value != '' else 0
    
    valor_contrato = 2000
    valor_parcela = valor_contrato / num_parcelas if num_parcelas > 0 else 0
    
    # Distribuir parcelas nos primeiros N meses
    linha_parcelas = []
    for mes in range(12):
        if mes < num_parcelas:
            linha_parcelas.append(formatar_moeda(valor_parcela))
        else:
            linha_parcelas.append('R$ 0,00')
    
    # Retornar estrutura
    return {
        'headers': headers,
        'aluguel': linha_aluguel,
        'parcelas': linha_parcelas,
        'csv_rows': [headers, linha_aluguel, linha_parcelas]
    }


def salvar_resultado_csv():
    """Salva o resultado no arquivo CSV"""
    import csv
    
    estrutura = gerar_estrutura_csv()
    
    with open("resultados_orcamento.csv", "w", newline="") as file:
        writer = csv.writer(file)
        for row in estrutura['csv_rows']:
            writer.writerow(row)


for button in document.querySelectorAll('.next-button'):
    button.bind('click', avancar)

for radio in tipo_inputs:
    radio.bind('change', on_tipo_change)

refresh_visibility()