/**
 * Script para gerar e fazer download do CSV com orçamento
 * Usa valores calculados pelo Python (Brython)
 */

// Função para formatar moeda
function formatarMoeda(valor) {
    return 'R$ ' + valor.toFixed(2).replace('.', ',');
}

// Função para gerar conteúdo CSV
function gerarCSV() {
    const valorAluguel = window.valorAluguel || 0;
    const numeroParcelas = window.numeroParcelas || 0;
    const valorContrato = window.valorContrato || 2000;
    const valorParcela = numeroParcelas > 0 ? valorContrato / numeroParcelas : 0;

    // Headers
    const meses = [
        'Més 1', 'Més 2', 'Més 3', 'Més 4', 'Més 5', 'Més 6',
        'Més 7', 'Més 8', 'Més 9', 'Més 10', 'Més 11', 'Més 12'
    ];

    // Linha de aluguel (repetido todos os meses)
    const linhaAluguel = meses.map(() => formatarMoeda(valorAluguel));

    // Linha de parcelas (distribuído nos primeiros N meses)
    const linhaParcelas = meses.map((_, index) => {
        if (index < numeroParcelas) {
            return formatarMoeda(valorParcela);
        }
        return 'R$ 0,00';
    });

    // Linha de total mensal (aluguel + parcela)
    const linhaTotal = meses.map((_, index) => {
        const total = valorAluguel + (index < numeroParcelas ? valorParcela : 0);
        return formatarMoeda(total);
    });

    // Montar CSV com separador ; (padrão Brasil)
    const linhas = [
        meses.join(';'),
        linhaAluguel.join(';'),
        linhaParcelas.join(';'),
        linhaTotal.join(';')
    ];

    return linhas.join('\n');
}

// Função para fazer download do CSV
function fazerDownloadCSV() {
    const conteudoCSV = gerarCSV();
    const blob = new Blob([conteudoCSV], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);

    link.setAttribute('href', url);
    link.setAttribute('download', 'orcamento_imobiliaria.csv');
    link.style.visibility = 'hidden';

    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}

// Conectar ao botão quando o documento estiver pronto
document.addEventListener('DOMContentLoaded', function() {
    const botao = document.getElementById('resultado-submit-button');
    if (botao) {
        botao.addEventListener('click', fazerDownloadCSV);
    }
});
