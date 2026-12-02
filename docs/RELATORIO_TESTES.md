# Relatório de testes e critérios de aceite

## Ambiente

**Revisão de 1º de dezembro de 2026.** A suíte atual executou 37 testes sem falhas. Oito testes adicionais cobrem validações semânticas de valores numéricos, saída legível do estado, nomes usados em eventos e equivalência do runtime entre o interpretador e o Python gerado. A avaliação do eixo B, reproduzível com `python -m experiments.evaluate_semantics`, compilou 26 programas sintaticamente válidos com um erro semântico proposital e oito controles válidos: 26 diagnósticos com código e posição esperados, nenhum escape e nenhum falso positivo nos controles. Os dados por caso estão em `experiments/semantic_results.json`.

- Data da execução: 1º de dezembro de 2026
- Python: 3.12.10 (compatibilidade declarada: 3.11 ou superior)
- Dependências de runtime: biblioteca padrão
- Comando: `python -m unittest discover -s tests -v`

## Cobertura funcional

| Critério | Evidência automatizada |
| --- | --- |
| Compilar ao menos três programas válidos | `test_all_valid_examples_compile` compila quatro arquivos `.gl` |
| Indicar linha e coluna em programas inválidos | testes de lexer, parser, CLI e `test_all_invalid_examples_have_positioned_diagnostics` |
| Validar nomes, escopos, propriedades e tipos | `test_semantics.py` cobre duplicidades, ausências e tipos incompatíveis |
| Equivalência entre interpretador e Python | `test_generated_python_equivalence` compara snapshots completos |
| Duas ou mais otimizações seguras | `test_optimizer.py` verifica três classes e compara comportamento |
| IR serializável | `test_ir_json_roundtrip` escreve e reconstrói o programa |

## Casos válidos

1. `01_arena.gl`: entidades, colisão, dano e saída.
2. `02_movimento.gl`: repetição, movimento e precedência.
3. `03_cura.gl`: dano, cura, movimento e referências.
4. `04_otimizacoes.gl`: dobramento, identidades e eliminação de ações sem efeito.

## Casos inválidos

1. caractere desconhecido;
2. ponto e vírgula ausente;
3. entidade inexistente;
4. propriedade inexistente;
5. movimento com tipo incompatível.

## Resultado

A execução final registrou 37 testes aprovados e nenhuma falha. A CLI foi executada sobre os quatro exemplos válidos e os cinco inválidos. A arena demonstrou que `player.strength` reduz a vida do inimigo de 30 para 10, e `--show-state` exibiu o estado final com rótulos. Os programas inválidos retornaram diagnósticos léxicos, sintáticos ou semânticos com linha e coluna. Dano negativo dinâmico e contagem negativa de repetição foram rejeitados de forma equivalente pelo interpretador e pelo Python gerado.

