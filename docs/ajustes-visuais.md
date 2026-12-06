# Ajustes visuais pendentes

Observações de aparência que ficam para a fase de acabamento. Só entra aqui o que **não** quebra um requisito da spec: problemas de 360 px, alvo de toque, foco, teclado e estados de carregamento, erro e vazio são corrigidos na própria fase.

| # | Tela | Observação | Origem | Situação |
| --- | --- | --- | --- | --- |
| 1 | Login (e Cadastro) | Campos de e-mail e senha ficam com fundo azul quando o navegador preenche sozinho; volta ao normal ao digitar. Provável estilo `:-webkit-autofill` do Chrome; ajustar no tema. | Teste manual do usuário, 2026-12-02 | Corrigido no tema (fase 7) |
| 2 | Admin: diálogo de confirmação | Botões "Cancelar" e "Desativar" muito próximos em telas estreitas. | Verificação de 2026-12-02 | Adiado: só aparência, não quebra requisito; a entrega foi antecipada |
| 3 | Admin: avisos (Snackbar) | O aviso no rodapé cobre os botões do último cartão da lista até sumir. | Verificação de 2026-12-02 | Adiado: só aparência, não quebra requisito; a entrega foi antecipada |
| 4 | Admin: diálogo de categoria | O foco automático no campo Nome não pegou ao abrir; pelo teclado exige um Tab ou clique. Conferir se ocorre no celular de verdade. | Verificação de 2026-12-02 | Adiado: só aparência, não quebra requisito; a entrega foi antecipada |
