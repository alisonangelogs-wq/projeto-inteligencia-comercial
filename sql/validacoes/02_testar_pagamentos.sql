-- =====================================================
-- PROJETO: INTELIGÊNCIA COMERCIAL
-- OBJETIVO: testar regras de validação de pagamentos
-- OBSERVAÇÃO: todos os registros serão revertidos
-- =====================================================

BEGIN;

DO $$
DECLARE
    v_cliente_id BIGINT;
    v_produto_id BIGINT;
    v_pedido_id BIGINT;
    v_pedido_pendente_id BIGINT;
    v_pagamento_id BIGINT;
BEGIN

    -- 1. Criar cliente de teste

    INSERT INTO operacional.clientes (
        nome,
        tipo_cliente,
        cidade,
        estado,
        regiao,
        data_cadastro
    )
    VALUES (
        'Cliente Teste Pagamentos',
        'PF',
        'Recife',
        'PE',
        'Nordeste',
        '2025-01-01'
    )
    RETURNING cliente_id INTO v_cliente_id;

    -- 2. Criar produto de teste

    INSERT INTO operacional.produtos (
        sku,
        nome_produto,
        categoria,
        custo_unitario,
        preco_referencia
    )
    VALUES (
        'TESTE-PAG-001',
        'Produto Teste Pagamentos',
        'Informática',
        100.00,
        150.00
    )
    RETURNING produto_id INTO v_produto_id;

    -- 3. Criar pedido entregue

    INSERT INTO operacional.pedidos (
        cliente_id,
        data_pedido,
        status_pedido,
        canal_venda
    )
    VALUES (
        v_cliente_id,
        '2026-01-10',
        'entregue',
        'e_commerce'
    )
    RETURNING pedido_id INTO v_pedido_id;

    -- 4. Criar pedido para pagamento pendente

    INSERT INTO operacional.pedidos (
        cliente_id,
        data_pedido,
        status_pedido,
        canal_venda
    )
    VALUES (
        v_cliente_id,
        '2026-02-10',
        'em_processamento',
        'loja_fisica'
    )
    RETURNING pedido_id INTO v_pedido_pendente_id;

    -- 5. Teste: pagamento confirmado com data válida

    INSERT INTO operacional.pagamentos (
        pedido_id,
        data_pagamento,
        forma_pagamento,
        valor_pagamento,
        status_pagamento
    )
    VALUES (
        v_pedido_id,
        '2026-01-12',
        'pix',
        150.00,
        'confirmado'
    )
    RETURNING pagamento_id INTO v_pagamento_id;

    RAISE NOTICE
        'TESTE 1 APROVADO: pagamento confirmado com data válida.';

    -- 6. Teste: pagamento pendente sem data

    INSERT INTO operacional.pagamentos (
        pedido_id,
        data_pagamento,
        forma_pagamento,
        valor_pagamento,
        status_pagamento
    )
    VALUES (
        v_pedido_pendente_id,
        NULL,
        'boleto',
        150.00,
        'pendente'
    );

    RAISE NOTICE
        'TESTE 2 APROVADO: pagamento pendente sem data aceito.';

    -- 7. Teste: pagamento anterior ao pedido

    BEGIN

        INSERT INTO operacional.pagamentos (
            pedido_id,
            data_pagamento,
            forma_pagamento,
            valor_pagamento,
            status_pagamento
        )
        VALUES (
            v_pedido_id,
            '2026-01-09',
            'pix',
            150.00,
            'confirmado'
        );

        RAISE EXCEPTION
            'TESTE FALHOU: banco aceitou pagamento anterior ao pedido.';

    EXCEPTION
        WHEN raise_exception THEN

            IF SQLERRM =
                'A data do pagamento não pode ser anterior à data do pedido.'
            THEN
                RAISE NOTICE
                    'TESTE 3 APROVADO: pagamento anterior ao pedido rejeitado.';
            ELSE
                RAISE;
            END IF;

    END;

    -- 8. Teste: pagamento posterior ao período de análise

    BEGIN

        INSERT INTO operacional.pagamentos (
            pedido_id,
            data_pagamento,
            forma_pagamento,
            valor_pagamento,
            status_pagamento
        )
        VALUES (
            v_pedido_id,
            '2026-12-08',
            'pix',
            150.00,
            'confirmado'
        );

        RAISE EXCEPTION
            'TESTE FALHOU: banco aceitou pagamento fora do período.';

    EXCEPTION
        WHEN raise_exception THEN

            IF SQLERRM =
                'A data do pagamento ultrapassa o período de análise.'
            THEN
                RAISE NOTICE
                    'TESTE 4 APROVADO: pagamento fora do período rejeitado.';
            ELSE
                RAISE;
            END IF;

    END;

    -- 9. Teste: alterar pedido para data posterior ao pagamento

    BEGIN

        UPDATE operacional.pedidos
        SET data_pedido = '2026-01-13'
        WHERE pedido_id = v_pedido_id;

        RAISE EXCEPTION
            'TESTE FALHOU: banco permitiu alteração que invalida pagamento.';

    EXCEPTION
        WHEN raise_exception THEN

            IF SQLERRM LIKE
                'A alteração da data do pedido invalida o pagamento%'
            THEN
                RAISE NOTICE
                    'TESTE 5 APROVADO: alteração inválida do pedido rejeitada.';
            ELSE
                RAISE;
            END IF;

    END;

    -- 10. Teste: alterar pedido mantendo pagamento válido

    UPDATE operacional.pedidos
    SET data_pedido = '2026-01-11'
    WHERE pedido_id = v_pedido_id;

    RAISE NOTICE
        'TESTE 6 APROVADO: alteração válida da data do pedido aceita.';

END;
$$;

ROLLBACK;
