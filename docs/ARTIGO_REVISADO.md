# GameLang: projeto, implementação e avaliação semântica de uma linguagem para regras básicas de jogos

Victor Will dos Santos; João Pedro Pirani; Ryan Markus Maciel Araujo; Lucas dos Santos Garreto; Enzo Giuliano Cardoso Santana

Centro Universitário Adventista de São Paulo (UNASP-SP), Ciência da Computação

Projeto e Implementação de Compiladores, 2026/2

## Resumo

Este artigo descreve a GameLang, uma linguagem específica de domínio voltada à descrição e execução de regras textuais de jogos. A linguagem reúne entidades com propriedades, eventos de toque simulados, expressões, repetição e ações de dano, cura e movimento. Apresentam-se seu projeto, a implementação de um compilador em Python e uma avaliação da verificação semântica. O compilador contém análise léxica, análise sintática descendente recursiva, análise semântica em duas passagens, representação intermediária serializável, interpretador e geração de código Python. A avaliação foi conduzida com 26 programas sintaticamente válidos contendo um erro semântico intencional e oito programas válidos de controle. Na execução reproduzida em 2 de dezembro de 2026, os 26 erros foram detectados com o código de diagnóstico esperado e posição na fonte, sem escapes ou divergências; os oito controles foram aceitos, sem falsos positivos. A suíte automatizada também foi executada: 37 testes passaram. A demonstração da arena executou movimento, duas rodadas de combate e cura, terminando com vida 99 para o jogador e 6 para o inimigo. Os resultados se limitam aos casos e ao ambiente avaliados; não demonstram facilidade de aprendizagem, ganho de produtividade ou desempenho em jogos reais.

Palavras-chave: linguagem específica de domínio; compiladores; jogos digitais; análise semântica; avaliação de software.

## 1 Introdução

Regras de jogo costumam combinar estado, entidades e eventos. Mesmo uma regra simples — como reduzir a vida do jogador ao tocar um inimigo — precisa ser conectada a objetos, valores e chamadas de uma linguagem de propósito geral ou a uma biblioteca. Uma linguagem específica de domínio (DSL) oferece vocabulário e construções ajustados a uma classe delimitada de problemas. Essa especialização pode tornar certas descrições mais diretas, mas impõe limites de expressividade e exige decisões explícitas sobre domínio, sintaxe, implementação e manutenção (Mernik, Heering e Sloane, 2005).

A GameLang foi concebida como uma linguagem textual pequena para prototipar regras básicas de jogos. Seu escopo abrange entidades, propriedades numéricas, posições, eventos de toque informados pelo usuário, repetição e ações de dano, cura e deslocamento. O público-alvo de iniciantes e estudantes é uma intenção de projeto; este trabalho não mede se a linguagem é mais fácil para esses públicos. Em particular, a ferramenta não é uma engine: não renderiza cenas, não detecta colisões físicas e não recebe eventos de teclado.

O objetivo é descrever a linguagem e seu compilador, explicar decisões de projeto e avaliar a detecção de erros semânticos. A pergunta de avaliação é: entre programas sintaticamente corretos criados para conter um erro semântico, quantos são rejeitados com o diagnóstico esperado, e quantos programas válidos são aceitos? A equipe escolheu esse eixo porque permite testar diretamente uma propriedade central do compilador sem alegar benefícios de usabilidade ou produtividade que não foram medidos.

As contribuições são: (1) uma linguagem executável com análise semântica própria do domínio; (2) duas rotas de execução — interpretação e código Python gerado — apoiadas por um runtime comum; e (3) uma avaliação reproduzível com casos inválidos, controles válidos, critérios de acerto explícitos e discussão das limitações. A organização do artigo é a seguinte: a Seção 2 situa o trabalho; a Seção 3 apresenta a linguagem; a Seção 4 descreve o compilador; a Seção 5 detalha e interpreta a avaliação; e as Seções 6 e 7 tratam das limitações e conclusões.

## 2 Fundamentação e trabalhos relacionados

Uma DSL é projetada para representar conceitos e operações de um domínio delimitado. Mernik, Heering e Sloane descrevem o desenvolvimento de DSLs como um processo que inclui decidir se uma linguagem própria é adequada, analisar o domínio, projetar a linguagem e implementá-la (Mernik, Heering e Sloane, 2005). Essa perspectiva é pertinente à GameLang: a escolha da linguagem deve ser justificada pelo que ela permite verificar e comunicar, não apenas pela possibilidade de criar uma sintaxe nova.

O mapeamento sistemático de Kosar, Bohra e Mernik examinou a literatura de DSLs e identificou, entre outros pontos, uma concentração em técnicas e métodos e menor presença de pesquisas que avaliem empiricamente a efetividade das abordagens (Kosar, Bohra e Mernik, 2016). Essa observação não prova que toda DSL precise de experimento com usuários, mas reforça a necessidade de declarar o que foi medido e o que os dados não permitem concluir. Por isso, a avaliação deste artigo se restringe a erros semânticos construídos e a controles válidos.

No domínio de jogos, van Rozen mapeia linguagens, notações, padrões e ferramentas usados em atividades de design e desenvolvimento, mostrando que há abordagens com objetivos e níveis de abstração diferentes (van Rozen, 2020). A GameLang ocupa um recorte deliberadamente menor: descreve regras de estado e resposta a eventos, sem modelar gráficos, áudio, física ou o ciclo completo de desenvolvimento de um jogo. Essa delimitação evita comparar o protótipo a ferramentas de game design que resolvem problemas distintos.

A implementação de uma DSL pode ser apoiada por geradores de parser, workbenches e frameworks. No mapeamento de Iung et al., foram identificadas 59 ferramentas com base em 230 artigos, o que ilustra a variedade de alternativas de engenharia disponíveis (Iung et al., 2020). A GameLang usa um parser manual porque sua gramática é pequena e a equipe precisava controlar diretamente a precedência e a localização dos erros. A escolha reduz dependências e facilita personalizar mensagens, mas transfere à equipe a responsabilidade de manter a gramática e os mecanismos de recuperação.

Essa escolha também caracteriza a GameLang como uma DSL externa: sua sintaxe textual é independente de Python e requer lexer e parser próprios. Uma DSL interna reaproveitaria a sintaxe e as ferramentas da linguagem hospedeira; uma DSL externa permite construir formas mais próximas do vocabulário do domínio, mas exige implementar e manter análise sintática, diagnósticos e ferramentas. Fowler (2010) discute essa escolha como dependente do contexto e dos custos de implementação. No projeto, a sintaxe externa torna os comandos de jogo explícitos durante a apresentação, mas não comprova que iniciantes aprendam mais facilmente.

Parr (2009) descreve padrões recorrentes para construir parsers, árvores sintáticas, tabelas de símbolos, verificadores de tipos e interpretadores. A implementação da GameLang combina alguns desses elementos em um compilador próprio, sem um gerador de gramática ou um ambiente de desenvolvimento especializado. Essa abordagem facilita observar as etapas estudadas na disciplina, mas deixa a equipe responsável por manter regras, precedência, recuperação de erros e diagnósticos à medida que a linguagem crescer.

## 3 Projeto da linguagem GameLang

### 3.1 Propósito, dados e construções

A unidade principal do programa é uma entidade declarada com a palavra-chave entity. Cada entidade recebe um nome global e possui propriedades, como health, strength, attack e coordenadas x e y. As propriedades iniciais são expressões numéricas constantes. O programa também usa valores booleanos e expressões relacionais e lógicas; a posição é representada como um par ordenado (x, y), exigido pela ação move. A ação print aceita textos e valores calculados.

As regras são descritas por blocos when A touches B. O compilador registra esses blocos como eventos; o runtime só os executa quando recebe, pela linha de comando, uma solicitação de toque entre entidades. Portanto, a expressão “toque” representa um evento de entrada simulado, e não uma colisão calculada a partir de coordenadas. Dentro dos blocos, damage altera a propriedade de vida, heal restaura vida e move altera posição. repeat executa um bloco um número determinado de vezes. Operadores aritméticos, relacionais, de igualdade e booleanos seguem níveis de precedência definidos.

O Programa 1 a seguir apresenta uma entrada completa da linguagem, extraída do exemplo principal utilizado na demonstração. Ele declara jogador, inimigo e kit médico; aproxima o jogador; executa duas rodadas de combate quando recebe o toque correspondente; e aplica cura em um segundo evento.

**Programa 1 — recorte do exemplo da arena**

```gamelang
entity player {
    health = 100;
    strength = 20;
    x = 0;
    y = 0;
}

when player touches enemy {
    repeat 2 {
        damage enemy by player.strength + 2;
        damage player by enemy.attack;
    }
}
```

Fonte: recorte de `examples/01_arena.gl`.

### 3.2 Decisões de projeto

A primeira decisão foi escrever o parser manualmente, em vez de usar um gerador. Um parser descendente recursivo combina com a gramática pequena e permite associar a mensagem de erro ao token e à posição que o analisador está processando. A alternativa de um gerador poderia automatizar parte da construção e escalar melhor diante de uma gramática maior; em contrapartida, exigiria configurar a ferramenta e adaptar as mensagens ao formato de diagnóstico desejado. O custo da opção manual é manter precedência, regras e recuperação de erro sem assistência de um workbench. Técnicas de análise e geração de compiladores são tratadas em textos de referência da área (Aho et al., 2006; Cooper e Torczon, 2011).

A segunda decisão foi representar o toque como evento explícito de execução, em vez de integrar um motor de física. O evento fornecido na CLI torna as regras testáveis em um processo determinístico e dispensa dependências gráficas. A alternativa permitiria responder a colisões espaciais reais, mas ampliaria o escopo para física, atualização de quadros e integração com uma engine. A escolha limita a GameLang a simulações textuais de regras.

A terceira decisão foi manter nomes de entidades globais e propriedades locais a cada entidade, sem variáveis locais ou funções definidas pelo usuário. Essa organização permite referenciar uma entidade em um evento ou uma propriedade como player.health e detectar nomes e atributos inexistentes antes da execução. Um escopo mais geral aumentaria a expressividade, mas também exigiria novas regras para declaração, resolução de nomes e tipos. As propriedades iniciais constantes reduzem dependências entre declarações e tornam a inicialização previsível, ao custo de impedir que um valor inicial dependa de outra entidade.

Em conjunto, essas decisões formam um contrato entre fonte, compilador e runtime. A análise estática verifica o que pode ser conhecido antes da execução — por exemplo, se a entidade existe e se possui health para receber dano —, enquanto efeitos dependentes do estado, como o valor final da vida após várias rodadas, são observados durante a execução. O compilador, portanto, evita algumas classes de erro antes de executar, mas não garante que toda regra de jogo seja segura ou equilibrada. Essa separação entre estrutura, tipos e comportamento dinâmico é central na organização de compiladores (Aho et al., 2006; Cooper e Torczon, 2011).

## 4 Implementação

O compilador foi implementado em Python e organiza o processamento em etapas. O analisador léxico reconhece palavras reservadas, identificadores, números, textos, comentários e operadores; cada token conserva arquivo, linha e coluna. O parser descendente constrói uma árvore sintática abstrata (AST) e implementa a precedência por níveis de expressão. A análise semântica ocorre em duas passagens: a primeira registra entidades e propriedades; a segunda valida eventos, nomes, ações e tipos. Essa separação impede que um programa sintaticamente válido, mas semanticamente inválido, chegue à execução, seguindo a organização convencional de um front-end de compilador (Aho et al., 2006; Cooper e Torczon, 2011).

A validação inclui duplicidade de entidades e propriedades, referências a nomes desconhecidos, atributos ausentes e tipos incompatíveis. Regras do domínio exigem health em entidades que recebem dano ou cura e x e y nas entidades deslocadas. A ação move requer uma posição no formato de par ordenado; uma quantidade escalar no lugar do par é rejeitada. Os diagnósticos registram fase, código, mensagem e posição na fonte GameLang, para que a equipe possa relacionar o erro à linha original, antes da geração de código.

**Exemplo real de erro semântico posicionado.** O arquivo `examples/invalid/05_tipo.gl` contém um programa sintaticamente válido, mas a ação `move` recebe um escalar em vez de uma posição:

```gamelang
entity player {
    health = 100;
    x = 0;
    y = 0;
}

move player by 10;
```

Executado na raiz do projeto com `python -m gamelang check examples/invalid/05_tipo.gl`, o compilador produziu:

```text
examples\invalid\05_tipo.gl:7:16: erro semantico [S012]: movimento exige uma posicao no formato (x, y)
```

Após a validação, o programa é convertido para uma representação intermediária (IR) que registra entidades, instruções e eventos. A IR possui formato serializável em JSON, com identificador e versão, o que permite testar a conversão e a reconstrução do programa. O interpretador executa essa representação; a segunda rota gera Python que invoca o runtime do próprio pacote. Compartilhar o runtime reduz a duplicação das regras de estado entre as rotas e facilita comparar resultados. A contrapartida é que o código gerado depende de gamelang.runtime estar instalado ou disponível no caminho de importação.

A IR também funciona como ponto de observação entre a análise e a execução: sua serialização permite verificar se entidades, propriedades, instruções e eventos foram preservados na conversão. Como interpretador e código gerado recorrem ao mesmo runtime, a comparação entre snapshots testa sobretudo a integração das rotas e a geração correta das chamadas; ela não é uma prova matemática de equivalência. Essa organização é adequada à dimensão do protótipo e se relaciona à separação entre representação intermediária, otimização e backend discutida na engenharia de compiladores (Cooper e Torczon, 2011; Parr, 2009).

A otimização opcional aplica dobramento de constantes, identidades algébricas seguras e remoção de ações sem efeito. A revisão da implementação revelou dois problemas de equivalência. Primeiro, a regra que transformava qualquer expressão multiplicada por zero em zero podia remover um erro observável: (1 / player.x) * 0 deixaria de sinalizar divisão por zero quando x fosse zero. A transformação foi restringida a situações em que a avaliação é segura. Segundo, o interpretador avaliava o segundo operando de and e or mesmo quando a semântica de curto-circuito não exigia isso, divergindo do Python gerado; a avaliação condicional do operando foi corrigida e coberta por teste de regressão, conforme a semântica documentada da linguagem Python (Python Software Foundation, [s. d.]a). Também foram reforçadas as validações de valores negativos e de compatibilidade entre tipos numéricos. Esses defeitos mostram por que a comparação entre rotas precisa observar erros e estado final, além de verificar se o código gerado é sintaticamente válido.

## 5 Avaliação

### 5.1 Protocolo

A avaliação examina a pergunta “A verificação semântica funciona?”, correspondente ao eixo B proposto no enunciado da atividade. A equipe preparou 26 programas sintaticamente válidos, cada um contendo um erro semântico intencional, e oito programas válidos de controle. Os casos negativos foram distribuídos entre nomes e escopos, inicialização de propriedades, operações do domínio, repetição e tipos de expressão. Os controles exercitam dano, cura, movimento, repetição, eventos, precedência, booleanos e escopo.

O script experiments/evaluate_semantics.py compila cada fonte, registra o resultado, o código de diagnóstico, a linha e a coluna, e grava os dados individuais em experiments/semantic_results.json. Um caso negativo só contou como detectado se a fase indicada fosse semântica, o código coincidisse com o previsto e a linha e a coluna fossem positivas. Rejeição léxica ou sintática, escape para execução ou código divergente não foi contabilizado como acerto. Qualquer rejeição de um controle válido foi contada como falso positivo. A análise foi executada separadamente da suíte de regressão, evitando somar programas da amostra semântica ao número de testes automatizados.

A suíte de regressão complementa essa amostra com testes das etapas do compilador e das transformações: lexer, parser, análise semântica, serialização da IR, otimizações e comparação do estado produzido pelo interpretador e pelo Python gerado. A biblioteca unittest oferece mecanismos para organizar, descobrir e executar testes automatizados em Python (Python Software Foundation, [s. d.]b). O uso de casos válidos e inválidos, expectativas explícitas e verificações de regressão segue práticas tradicionais de teste de software (Myers, Sandler e Badgett, 2012).

A literatura também discute geração automática de entradas por execução simbólica, modelos, combinações, aleatoriedade e busca (Anand et al., 2013). A avaliação da GameLang não implementa geração automática: os 26 casos foram elaborados manualmente, com uma falha conhecida e um diagnóstico esperado. Essa escolha é compatível com o objetivo delimitado, que é verificar regras semânticas específicas, mas deixa combinações não antecipadas fora da amostra. A exigência de comparar resultado observado com o esperado corresponde ao problema do oráculo de teste, isto é, definir como distinguir comportamento correto de incorreto (Barr et al., 2015). A terminologia sobre casos de teste e resultados é usada de forma consistente com o glossário do ISTQB (ISTQB, [s. d.]).

### 5.2 Resultados

A Tabela 1 resume a execução local realizada em 2 de dezembro de 2026, com Python 3.12.10. Os 26 programas defeituosos foram rejeitados com a fase, o código e a posição esperados. Os oito controles foram aceitos. Na suíte automatizada, os 37 testes passaram sem falhas. Quatro exemplos válidos principais, de `01_arena.gl` a `04_otimizacoes.gl`, foram executados no protocolo descrito no relatório de testes; cinco arquivos inválidos apresentaram diagnóstico posicionado.

**Tabela 1 — Síntese dos resultados da avaliação**

| Indicador | Base | Resultado |
|---|---:|---|
| Erros semânticos | 26 | 26 detectados |
| Controles válidos | 8 | 0 falsos positivos |
| Testes unitários | 37 | 37 aprovados |
| Casos válidos-base | 4 | 4 executados |
| Exemplos inválidos | 5 | 5 com diagnóstico |

Fonte: execução local do projeto GameLang em 2 dez. 2026.

A contagem de quatro exemplos refere-se ao conjunto-base descrito no relatório. A cópia atual também contém `05_arena_apresentacao.gl`; o teste `test_all_valid_examples_compile` percorre todos os arquivos `examples/*.gl` e, nesta revisão, compilou esse quinto exemplo adicional. Assim, preserva-se a métrica histórica do protocolo e se registra separadamente a validação do arquivo de apresentação. A proporção de detecção na amostra foi 26/26 (100%). A proporção observada de controles rejeitados foi 0/8 (0%). Esses percentuais descrevem somente o conjunto construído pela equipe. Na demonstração de arena, dois deslocamentos levaram player.x de 0 a 2. Após o evento player–enemy, duas rodadas reduziram a vida do inimigo de 50 para 6 e a do jogador de 100 para 84. O evento player–medkit elevou a vida do jogador para 99. O comando de reprodução é repetível e a saída permite confrontar a regra descrita com o estado final exibido pela CLI.

Além da avaliação semântica, a suíte verifica análise léxica e sintática, precedência, diagnósticos posicionados, regras de tipos, otimizações, serialização da IR e equivalência de snapshots entre interpretador e Python gerado. A arena também foi executada pelas rotas comparadas nos testes, incluindo o cálculo de dano a partir de propriedades. Esse conjunto é evidência funcional para a versão examinada; não é uma medida de desempenho e não equivale a uma prova formal de equivalência.

A interpretação deve considerar a origem dos casos. Eles foram preparados pelos mesmos integrantes que implementaram as regras, portanto podem refletir os cenários que a equipe esperava encontrar. Além disso, os oito controles são poucos para estimar uma taxa geral de falsos positivos. O uso de critérios explícitos melhora a rastreabilidade, mas não elimina ameaças à validade de uma avaliação empírica; resultados sobre essa amostra não permitem inferir o comportamento em todos os programas possíveis (Wohlin et al., 2012).

Além disso, a validade dos resultados pode ser examinada por quatro ângulos: a validade de construto depende de a métrica representar adequadamente “detecção correta”; a validade interna é limitada pela criação dos casos pelos próprios desenvolvedores; a validade externa é reduzida por se avaliar uma única linguagem e poucos controles; e a validade de conclusão permanece condicionada ao tamanho da amostra. O registro dos códigos esperados e a presença de controles válidos reduzem ambiguidades na classificação, mas não substituem revisão independente dos casos nem permitem generalizar os percentuais para todos os programas (Wohlin et al., 2012).

## 6 Limitações

A GameLang não é uma engine nem uma linguagem de propósito geral. Não produz gráficos ou áudio, não lê teclado continuamente e não detecta colisões físicas; os eventos de toque são informados pelo usuário. A linguagem também não possui condicionais, funções definidas pelo usuário, variáveis locais ou sistema de módulos. Essas ausências decorrem do recorte feito para manter o compilador pequeno e executável no prazo da atividade, mas restringem os tipos de regras e programas que podem ser representados.

As propriedades de entidade começam com valores numéricos constantes. O gerador Python depende do runtime gamelang; portanto, o arquivo produzido não é autossuficiente. Divisão por zero dependente do estado é um erro de execução, não uma condição que a análise semântica prove impossível. As rotas de execução foram comparadas nos cenários da suíte, mas não há prova de que preservem comportamento para todos os programas. O runtime rejeita valores negativos de dano e contagens negativas de repetição, mas outras regras de jogo, como limitar a vida máxima ou impedir que health fique negativa, dependem do programa e ainda não são garantidas automaticamente.

A avaliação foi feita em um ambiente com Python 3.12.10, enquanto o projeto declara suporte a Python 3.11 ou superior; não foram comparadas várias versões, máquinas ou sistemas operacionais. Não houve avaliação de usabilidade com participantes externos, comparação quantitativa com implementações em Python, medição de desempenho ou acompanhamento do tempo de desenvolvimento por fase. Assim, este artigo não sustenta que a GameLang seja mais fácil, mais curta ou mais rápida que uma linguagem de propósito geral.

## 7 Conclusão

A GameLang implementa uma linguagem executável para regras textuais de jogos, com análise semântica, representação intermediária, interpretação e geração de Python. Na avaliação, detectou **26/26 erros semânticos**, aceitou **8/8 controles válidos (0/8 falsos positivos)** e passou nos **37/37 testes unitários**; foram executados quatro exemplos-base e rejeitados cinco inválidos com diagnóstico posicionado; o teste atual também compilou o exemplo adicional `05_arena_apresentacao.gl`. A arena terminou com `player.x = 2`, `player.health = 99` e `enemy.health = 6`. Esses resultados sustentam o funcionamento nos casos verificados, sem demonstrar usabilidade ou generalização para todos os programas. Como próximos passos, propõem-se revisão independente dos casos, testes com iniciantes e limites de execução para repetições grandes.

## Disponibilidade e reprodução

O repositório público do projeto é: [https://github.com/polarlu/gamelang-compiler-unasp-2026](https://github.com/polarlu/gamelang-compiler-unasp-2026). Para reproduzir, clone o projeto e execute os comandos abaixo no PowerShell.

No PowerShell, execute a partir de uma pasta de trabalho:

```powershell
$repo = 'https://github.com/' +
        'polarlu/' +
        'gamelang-compiler-unasp-2026.git'
git clone $repo GameLang
cd GameLang
python -m unittest discover -s tests -v
python -m experiments.evaluate_semantics
python -m gamelang run examples/01_arena.gl `
    --touch player,enemy `
    --touch player,medkit `
    --show-state
```

O projeto requer Python 3.11 ou superior e não declara dependências externas de runtime. Os comandos foram conferidos contra os arquivos e as opções atuais da CLI; a arena simula os dois eventos para reproduzir também a cura e o estado final.

## Referências

AHO, Alfred V.; LAM, Monica S.; SETHI, Ravi; ULLMAN, Jeffrey D. *Compilers: principles, techniques, and tools*. 2. ed. Boston: Pearson, 2006. 

ANAND, Saswat; BURKE, Edmund K.; CHEN, Tsong Yueh; CLARK, John A.; COHEN, Myra B.; GRIESKAMP, Wolfgang; HARMAN, Mark; HARROLD, Mary Jean; McMINN, Phil; BERTOLINO, Antonia; LI, J. Jenny; ZHU, Hong. *An orchestrated survey of methodologies for automated software test case generation.* *Journal of Systems and Software*, v. 86, n. 8, p. 1978–2001, 2013. DOI: https://doi.org/10.1016/j.jss.2013.02.061.

BARR, Earl T.; HARMAN, Mark; McMINN, Phil; SHAHBAZ, Muzammil; YOO, Shin. *The oracle problem in software testing: a survey.* *IEEE Transactions on Software Engineering*, v. 41, n. 5, p. 507–525, 2015. DOI: https://doi.org/10.1109/TSE.2014.2372785.

COOPER, Keith D.; TORCZON, Linda. *Engineering a compiler*. 2. ed. Burlington: Morgan Kaufmann, 2011. 

FOWLER, Martin. *Domain-specific languages*. Boston: Addison-Wesley Professional, 2010. 

ISTQB. *Glossary of testing terms.* Version 4.8.2. [S. l.], [s. d.]. Disponível em: https://glossary.istqb.org/. Acesso em: 2 dez. 2026.

IUNG, Aníbal; CARBONELL, João; MARCHEZAN, Luciano; RODRIGUES, Elder; BERNARDINO, Maicon; BASSO, Fabio Paulo; MEDEIROS, Bruno. *Systematic mapping study on domain-specific language development tools.* *Empirical Software Engineering*, v. 25, n. 5, p. 4205–4249, 2020. DOI: https://doi.org/10.1007/s10664-020-09872-1.

KOSAR, Tomaž; BOHRA, Sudev; MERNIK, Marjan. *Domain-specific languages: a systematic mapping study.* *Information and Software Technology*, v. 71, p. 77–91, 2016. DOI: https://doi.org/10.1016/j.infsof.2015.11.001.

MERNIK, Marjan; HEERING, Jan; SLOANE, Anthony M. *When and how to develop domain-specific languages.* *ACM Computing Surveys*, v. 37, n. 4, p. 316–344, 2005. DOI: https://doi.org/10.1145/1118890.1118892.

MYERS, Glenford J.; SANDLER, Corey; BADGETT, Tom. *The art of software testing*. 3. ed. Hoboken: Wiley, 2012. DOI: https://doi.org/10.1002/9781119202486.

PARR, Terence. *Language implementation patterns: create your own domain-specific and general programming languages*. [S. l.]: Pragmatic Bookshelf, 2009. 

PYTHON SOFTWARE FOUNDATION. *The Python language reference: expressions*. Python 3.11 documentation. [S. l.], [s. d.]a. Disponível em: https://docs.python.org/3.11/reference/expressions.html. Acesso em: 2 dez. 2026.

PYTHON SOFTWARE FOUNDATION. *unittest: unit testing framework.* Python 3.11 documentation. [S. l.], [s. d.]b. Disponível em: https://docs.python.org/3.11/library/unittest.html. Acesso em: 2 dez. 2026.

VAN ROZEN, Riemer. *Languages of games and play: a systematic mapping study.* *ACM Computing Surveys*, v. 53, n. 6, art. 123, 2020. DOI: https://doi.org/10.1145/3412843.

WOHLIN, Claes; RUNESON, Per; HÖST, Martin; OHLSSON, Magnus C.; REGNELL, Björn; WESSLÉN, Anders. *Experimentation in software engineering.* Berlin: Springer, 2012. DOI: https://doi.org/10.1007/978-3-642-29044-2.