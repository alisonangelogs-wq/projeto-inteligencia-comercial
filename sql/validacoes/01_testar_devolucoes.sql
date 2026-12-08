-- =====================================================
-- PROJETO: INTELIGÊNCIA COMERCIAL
-- OBJETIVO: testar regras de devoluções
-- OBSERVAÇÃO: todos os registros serão revertidos
-- =====================================================

BEGIN;

DO $$
DECLARE
    v_cliente_id BIGINT;
    v_produto_id BIGINT;
    v_pedido_id BIGINT;
    v_item_id BIGINT;
    v_total_devolvido BIGINT;
BEGIN

    -- 1. Criar cliente de teste

    INSERT INTO operacional.clientes (
        nome,
        tipo_cliente,
        email,
        cidade,
        estado,
        regiao,
        data_cadastro
    )
    VALUES (
        'Cliente Teste Devoluções',
        'PF',
        'teste@exemplo.com',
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
        'TESTE-DEV-001',
        'Produto Teste Devoluções',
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

    -- 4. Criar item com três unidades

    INSERT INTO operacional.itens_pedido (
        pedido_id,
        produto_id,
        quantidade,
        preco_unitario,
        custo_unitario_venda,
        desconto_total
    )
    VALUES (
        v_pedido_id,
        v_produto_id,
        3,
        150.00,
        100.00,
        0.00
    )
    RETURNING item_id INTO v_item_id;

    -- 5. Teste: devolução parcial válida

    INSERT INTO operacional.devolucoes (
        item_id,
        data_devolucao,
        quantidade_devolvida,
        motivo
    )
    VALUES (
        v_item_id,
        '2026-01-15',
        1,
        'Teste de devolução parcial'
    );

    RAISE NOTICE
        'TESTE 1 APROVADO: devolução parcial aceita.';

    -- 6. Teste: segunda devolução parcial válida

    INSERT INTO operacional.devolucoes (
        item_id,
        data_devolucao,
        quantidade_devolvida,
        motivo
    )
    VALUES (
        v_item_id,
        '2026-01-16',
        2,
        'Teste de devolução complementar'
    );

    RAISE NOTICE
        'TESTE 2 APROVADO: devolução complementar aceita.';

    -- 7. Teste: impedir devolução acima da quantidade vendida

    BEGIN

        INSERT INTO operacional.devolucoes (
            item_id,
            data_devolucao,
            quantidade_devolvida,
            motivo
        )
        VALUES (
            v_item_id,
            '2026-01-17',
            1,
            'Teste de excesso'
        );

        RAISE EXCEPTION
            'TESTE FALHOU: o banco aceitou quantidade excedente.';

    EXCEPTION
        WHEN raise_exception THEN

            IF SQLERRM LIKE
                'Quantidade devolvida excede a quantidade vendida%'
            THEN
                RAISE NOTICE
                    'TESTE 3 APROVADO: excesso de devolução rejeitado.';
            ELSE
                RAISE;
            END IF;

    END;

    -- 8. Teste: impedir devolução anterior à venda

    BEGIN

        INSERT INTO operacional.devolucoes (
            item_id,
            data_devolucao,
            quantidade_devolvida,
            motivo
        )
        VALUES (
            v_item_id,
            '2026-01-09',
            1,
            'Teste de data inválida'
        );

        RAISE EXCEPTION
            'TESTE FALHOU: o banco aceitou data anterior à venda.';

    EXCEPTION
        WHEN raise_exception THEN

            IF SQLERRM =
                'A data da devolução não pode ser anterior à data do pedido.'
            THEN
                RAISE NOTICE
                    'TESTE 4 APROVADO: data anterior à venda rejeitada.';
            ELSE
                RAISE;
            END IF;

    END;

    -- 9. Conferir quantidade efetivamente devolvida

    SELECT COALESCE(SUM(quantidade_devolvida), 0)
    INTO v_total_devolvido
    FROM operacional.devolucoes
    WHERE item_id = v_item_id;

    IF v_total_devolvido <> 3 THEN
        RAISE EXCEPTION
            'TESTE FALHOU: quantidade devolvida inesperada: %.',
            v_total_devolvido;
    END IF;

    RAISE NOTICE
        'TESTE 5 APROVADO: total devolvido = % unidades.',
        v_total_devolvido;

END;
$$;

ROLLBACK;
