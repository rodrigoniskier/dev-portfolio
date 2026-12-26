# Padrão editorial e ordem dos cases — 26/12/2026

## Objetivo

As versões estáticas PT-BR e EN compartilham o manifesto `case-studies.json`
e o renderizador `render_cases.py`. Cada case usa exatamente o mesmo esquema:
título, domínio e estado, resumo, problema, solução, stack, arquitetura, evidências
técnicas, escopo e limites, links autorizados. Capturas pré-existentes de dados
sintéticos aparecem como módulo opcional de evidência; não criamos imagens fictícias.

## Prioridade editorial

A ordenação combina **50% complexidade técnica demonstrada e 50% relevância
para vagas júnior de ADS**. A primeira dimensão observa arquitetura, integridade
e modelagem de dados, integrações, tratamento de falhas, testes, reproduzibilidade
e operação. A segunda privilegia competências transferíveis (backend, SQL,
APIs, full stack, CI, segurança, documentação, comunicação e solução de problemas).
Empates priorizam demonstração ou código público verificáveis, testes robustos
e aderência ao tipo de vaga; domínio temático ou volume editorial não aumenta
a posição por si só. Os números do índice indicam a ordem de leitura, não notas
de empregabilidade nem garantia da percepção de recrutadores.

| Ordem | Case | Razão da posição |
|---:|---|---|
| 1 | GoRelay | Concorrência, idempotência, transações, testes com PostgreSQL real, CI e código público: referência de backend e confiabilidade. |
| 2 | RepoLens AI | API Python/FastAPI, indexação, RAG com fallback, avaliação reproduzível e repositório público. |
| 3 | OrçaFlow — Rodrigo Niskier Lab | Fluxo empresarial, estados, precisão monetária, integridade e regressão com banco real; vitrine navegável. |
| 4 | ClearTrace FinTech | Aritmética monetária, conciliação robusta, pipeline de dados e avaliação sintética; sem browser E2E. |
| 5 | Niskier AI Hub | Integrações de provedores, persistência local, roteamento e tratamento de falhas; código privado e limites do ambiente. |
| 6 | RN DocumentAI | Full stack, integração externa, webhook idempotente, armazenamento e CI; sem validar cobrança atual. |
| 7 | MAPD Casos | Django, gateway IA, fila, limites, fallback e jornada testada em navegador; código privado, controle de dados e escopo de piloto. |
| 8 | ComentaMed (SimulaMed) | Fila persistente, cotas, fallback e validação com mocks; projeto educacional privado e revisão de direitos/privacidade. |
| 9 | ExposiBot | Flask, persistência, integrações IA/pesquisa, documentos e CI com código público; sem demo operacional. |
| 10 | AulaPulse AI | Integração real, Node/TS, idempotência, testes e pós-validação manual; risco operacional preservado pela separação demo. |
| 11 | ATLAS Decision Lab | Modelagem quantitativa, testes de referência, sensibilidade e distribuição offline; menos backend transferível. |
| 12 | ClinicalTrack | Banco real dedicado na demo, autorização por vínculo, testes e evidências públicas; menor escopo de engenharia que os laboratórios líderes. |
| 13 | ExamForge AI | Workflow com controle humano, persistência, exportação e testes; IA da demo explicitamente simulada. |
| 14 | ServiceFlow | CRUD, SQL, filtro e exportação com demonstração pública; complexidade moderada. |
| 15 | TeamMural | Autenticação, autorização e mensagens com demo pública, suíte menor. |
| 16 | Escalas de Estágio – Medicina | Automação de processo real e validação de dados, mas sem evidência de revisão final de acesso e sem backend aberto. |
| 17 | ConsultaMed | Auth, RBAC, SQL e realtime, mas sem testes automatizados e validação de RLS pendente; acesso privado. |
| 18 | AEGIS Windows Security | C e invariantes testados em Linux, mas nunca executado em Windows; baixo grau de validação operacional relevante para vagas. |
| 19 | Voice PPT | Frontend multimodal com tratamento de ruído e fallback; arquivado, sem evidência recente de disponibilidade ou testes extensos. |
| 20 | Sola Scriptura | Arquitetura de informação e CI, domínio específico; não favorecer volume textual na classificação. |

Todos os vinte cases preexistentes permanecem no portfólio, incluindo seis que
antes eram links de uma seção à parte. Os catorze IDs originais seguem
válidos, mais seis novos; o fragmento `#outros-projetos` leva ao índice geral.

## Evidência e privacidade

- Counts, testes, tecnologias e limites vêm dos README/relatórios dos projetos
  e da documentação anterior do portfólio; não constituem reexecução de todos os
  projetos. Verificação pontual de CI não equivale a revalidação de sistemas.
- Os cinco cases de galeria preservam as 12 capturas WebP e a galeria existente,
  e GoRelay mantém sua captura original. Nenhuma tela é reconstruída ou inventada.
- Mantemos links já públicos de código (quando o repositório continua público) e
  demonstração já explicitamente pública. AulaPulse preserva o dashboard público
  já documentado; o código segue privado. As duas versões omitem links dos
  repositórios MAPD Casos e ConsultaMed porque estão privados. Não divulgamos
  endpoints de operação, dados pessoais, credenciais, compra de ComentaMed ou
  executáveis não homologados. Voice PPT é apresentado como repositório arquivado.
- Não se atribui experiência profissional remunerada a projetos pessoais, não se
  alega prontidão de produção, certificação, eficácia clínica/pedagógica ou
  proteção de segurança além da evidência explícita de cada projeto.

## Manutenção

Edite `case-studies.json`, gere as versões com `python render_cases.py` e
verifique a paridade com `python render_cases.py --check`. Execute
`python verify.py`, `python -m unittest discover -s tests -v` e
`node --check script.js` antes da publicação. O HTML resultante é estático,
selecionável e legível sem JavaScript; apenas a galeria usa JS.
