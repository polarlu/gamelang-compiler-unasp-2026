# Especificação da linguagem GameLang

**Equipe:** Victor Will dos Santos; João Pedro Pirani; Ryan Markus Maciel Araujo; Lucas dos Santos Garreto; Enzo Giuliano Cardoso Santana.  
**Disciplina:** Projeto e Implementação de Compiladores, UNASP-SP, 2026/2.  
**Versão descrita:** núcleo executável incluído neste pacote.

## 1. Propósito e público-alvo

A GameLang é uma linguagem específica de domínio para estudantes de programação, desenvolvedores iniciantes e criadores independentes de jogos que desejam descrever regras básicas de jogabilidade em texto. Seu foco é representar entidades com atributos, eventos de toque e ações simples sem exigir que o autor do programa escreva classes, registro de eventos ou controle de estado em Python. A GameLang não é uma engine: não desenha objetos e não calcula contato geométrico. O runtime recebe explicitamente um evento de toque para disparar uma regra. O tipo `posição`, representado por um par de números `(x, y)`, pertence ao domínio de movimento e complementa os tipos inteiro e real.

## 2. Programa completo comentado

O programa a seguir declara duas entidades, executa movimento repetido, mostra uma saída inicial e reage a um toque informado pelo comando `python -m gamelang run examples/01_arena.gl --touch player,enemy --show-state`.

```text
# Declara a entidade player no escopo global.
entity player {
    health = 100;  # Vida inicial, propriedade de player.
    x = 0;         # Coordenada horizontal inicial.
    y = 0;         # Coordenada vertical inicial.
}
# Declara outra entidade, cujo nome não pode repetir player.
entity enemy {
    health = 30;   # Vida do inimigo.
    x = 0;         # Coordenada horizontal do inimigo.
    y = 0;         # Coordenada vertical do inimigo.
}
# Repete duas vezes uma ação de movimento.
repeat 2 {
    move player by (2, 1);  # O par é um valor do tipo posição.
}
# Registra um tratador para o evento entre as entidades.
when player touches enemy {
    damage player by 10;    # Requer a propriedade player.health.
    print player.health;    # A referência qualificada produz 90.
}
print "pronto";             # Saída executada antes do toque: pronto.
```

O acesso a propriedades é sempre qualificado: `player.health` e `enemy.health` são nomes distintos. Nomes de entidades pertencem ao escopo global; nomes de propriedades pertencem apenas à entidade que os declara. O resultado esperado após um toque é `player.health = 90`, `player.x = 4`, `player.y = 2`, com saídas `pronto` e `90`, nessa ordem. A sintaxe e a saída podem ser conferidas com os comandos `check`, `ast` e `run` descritos no README.

## 3. Gramática em EBNF

```ebnf
programa    = { entidade | evento | instrucao } EOF ;
entidade    = "entity" identificador "{" { propriedade } "}" ;
propriedade = identificador "=" expressao ";" ;
evento      = "when" identificador "touches" identificador bloco ;
bloco       = "{" { instrucao } "}" ;
instrucao   = dano | cura | movimento | repeticao | saida ;
dano        = "damage" identificador "by" expressao ";" ;
cura        = "heal" identificador "by" expressao ";" ;
movimento   = "move" identificador "by" expressao ";" ;
repeticao   = "repeat" expressao bloco ;
saida       = "print" expressao ";" ;
expressao   = disjuncao ;
disjuncao   = conjuncao { "or" conjuncao } ;
conjuncao   = igualdade { "and" igualdade } ;
igualdade   = comparacao { ("==" | "!=") comparacao } ;
comparacao  = termo { ("<" | "<=" | ">" | ">=") termo } ;
termo       = fator { ("+" | "-") fator } ;
fator       = unaria { ("*" | "/" | "%") unaria } ;
unaria      = ("-" | "not") unaria | primaria ;
primaria    = numero | texto | "true" | "false"
            | identificador "." identificador
            | "(" expressao ")"
            | "(" expressao "," expressao ")" ;
identificador = (letra | "_") { letra | digito | "_" } ;
numero      = digito { digito } [ "." digito { digito } ] ;
texto       = '"' { caractere | escape } '"' ;
escape      = "\\n" | "\\t" | '\\"' | "\\\\" ;
comentario  = "#" { caractere_exceto_quebra }
            | "//" { caractere_exceto_quebra } ;
```

Operadores binários do mesmo nível associam à esquerda. A precedência, da maior para a menor, é: unários; `*`, `/`, `%`; `+`, `-`; comparações; igualdade; `and`; `or`. Parênteses agrupam expressões. Assim, `2 + 3 * 4` resulta em 14, enquanto `(2 + 3) * 4` resulta em 20.

## 4. Tabela dos tokens

| Categoria | Tokens | Exemplos e função |
| --- | --- | --- |
| Palavra reservada | `entity`, `when`, `touches` | Entidades e eventos |
| Ações e controle | `damage`, `heal`, `move`, `by`, `repeat`, `print` | Instruções |
| Literais e lógica | `NUMBER`, `STRING`, `true`, `false`, `and`, `or`, `not` | Valores e operações |
| Nome | `IDENT` | Identificadores de entidade e propriedade |
| Delimitadores | `{`, `}`, `(`, `)`, `;`, `,`, `.` | Blocos, pares, término e acesso |
| Atribuição e aritmética | `=`, `+`, `-`, `*`, `/`, `%` | Propriedades e expressões |
| Comparação | `==`, `!=`, `<`, `<=`, `>`, `>=` | Expressões booleanas |
| Fim de entrada | `EOF` | Término do programa |

Os comentários iniciados por `#` ou `//` são ignorados pelo lexer. Textos entre aspas duplas admitem os escapes `\\n`, `\\t`, `\\"` e `\\\\`. Tokens carregam linha e coluna para diagnósticos.

## 5. Verificação semântica do domínio

O analisador registra primeiro as entidades e suas propriedades. Depois verifica cada ação. `damage` e `heal` exigem uma entidade existente, propriedade `health` e quantidade numérica; `move` exige propriedades `x` e `y` e um valor do tipo posição com componentes numéricos. A regra funciona antes da geração de IR, interpretação ou Python.

**Programa aceito:**

```text
entity player { health = 100; x = 0; y = 0; }
damage player by 10;
move player by (2, 1);
print player.health;
```

**Programa rejeitado, embora sintaticamente correto:**

```text
entity player { x = 0; y = 0; }
damage player by 10;
```

Ao salvar o segundo programa como `invalido.gl`, a mensagem esperada é `invalido.gl:2:1: erro semantico [S006]: propriedade inexistente: player.health`. O arquivo fornecido `examples/invalid/05_tipo.gl` também demonstra rejeição semântica de `move` com um número em vez de posição: `05_tipo.gl:7:16: erro semantico [S012]: movimento exige uma posicao no formato (x, y)`.

Outras restrições: entidades e propriedades não podem ser duplicadas; propriedades iniciais devem receber expressões numéricas constantes; `repeat` exige contagem inteira e rejeita constantes negativas; referências devem apontar para propriedades declaradas. Dano e cura rejeitam quantidades negativas constantes, e o runtime também valida quantidades dinâmicas e contagens dinâmicas de repetição. Quando uma propriedade é inteira, uma ação não pode alterá-la com valor real; propriedades que aceitam frações devem ser inicializadas como reais, por exemplo `health = 100.0;`.

## 6. Construções consideradas e adiadas

| Construção | Alternativa considerada | Motivo para adiar |
| --- | --- | --- |
| Condicional `if` | Ramos dependentes de expressões booleanas | Aumentaria a gramática e o fluxo de controle antes de validar o núcleo de ações e eventos. Booleanos permanecem em expressões. |
| Funções do usuário e recursão | Reutilização de regras por chamadas | Exigiria parâmetros, escopo de ativação e verificação de chamadas, fora do escopo mínimo da disciplina. |
| Detecção geométrica automática | Calcular colisões pelas coordenadas | Exigiria formas, dimensões e atualização contínua, transformando o protótipo textual em parte de uma engine. |

As escolhas tornam a linguagem pequena e testável. A inclusão futura dessas construções deverá ser acompanhada de regras semânticas, mensagens de erro, exemplos e testes próprios.
