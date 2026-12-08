-- =====================================================
-- PROJETO: INTELIGÊNCIA COMERCIAL
-- OBJETIVO: testar proteções de integridade
-- TESTES: quantidade vendida e status do pedido
-- OBSERVAÇÃO: todos os registros serão revertidos
-- =====================================================

BEGIN;

DO $$
DECLARE
    v_cliente_id BIGINT;
    v_produto_id BIGINT;
    v_pedido_id BIGINT;
    v_item_id BIGINT;
    v_quantidade INTEGER;
    v_status VARCHAR(30);
BEGIN

    -- Preparação dos dados de teste

    INSERT INTO operacional.clientes (
        nome, tipo_cliente, cidade, estado,
        regiao, data_cadastro
    )
    VALUES (
        'Cliente Teste Integridade',
        'PF',
        'Recife',
        'PE',
        'Nordeste',
        DATE '2026-01-01'
    )
    RETURNING cliente_id INTO v_cliente_id;

    INSERT INTO operacional.produtos (
        sku, nome_produto, categoria,
        custo_unitario, preco_referencia
    )
    VALUES (
        'TESTE-INT-001',
        'Produto Teste Integridade',
        'Periféricos',
        100.00,
        150.00
    )
    RETURNING produto_id INTO v_produto_id;

    INSERT INTO operacional.pedidos (
        cliente_id, data_pedido,
        status_pedido, canal_venda
    )
    VALUES (
        v_cliente_id,
        DATE '2026-02-01',
        'entregue',
        'e_commerce'
    )
    RETURNING pedido_id INTO v_pedido_id;

    INSERT INTO operacional.itens_pedido (
        pedido_id, produto_id, quantidade,
        preco_unitario, custo_unitario_venda,
        desconto_total
    )
    VALUES (
        v_pedido_id,
        v_produto_id,
        5,
        150.00,
        100.00,
        0
    )
    RETURNING item_id INTO v_item_id;

    INSERT INTO operacional.devolucoes (
        item_id, data_devolucao,
        quantidade_devolvida, motivo
    )
    VALUES (
        v_item_id,
        DATE '2026-02-10',
        3,
        'Teste de integridade'
    );

    RAISE NOTICE 'Preparação concluída: venda de 5 unidades e devolução de 3.';

    -- TESTE 1: impedir redução abaixo da quantidade devolvida

    BEGIN
        UPDATE operacional.itens_pedido
        SET quantidade = 2
        WHERE item_id = v_item_id;

        RAISE EXCEPTION
            'TESTE 1 FALHOU: redução inválida foi aceita.';

    EXCEPTION
        WHEN raise_exception THEN
            IF SQLERRM LIKE 'TESTE 1 FALHOU:%' THEN
                RAISE;
            END IF;

            RAISE NOTICE 'TESTE 1 APROVADO: redução inválida rejeitada.';
    END;

    -- TESTE 2: permitir redução até a quantidade devolvida

    UPDATE operacional.itens_pedido
    SET quantidade = 3
    WHERE item_id = v_item_id;

    SELECT quantidade
    INTO v_quantidade
    FROM operacional.itens_pedido
    WHERE item_id = v_item_id;

    IF v_quantidade <> 3 THEN
        RAISE EXCEPTION
            'TESTE 2 FALHOU: redução válida não foi aceita.';
    END IF;

    RAISE NOTICE 'TESTE 2 APROVADO: quantidade igual ao total devolvido aceita.';

    -- TESTE 3: impedir alteração do status com devolução

    BEGIN
        UPDATE operacional.pedidos
        SET status_pedido = 'cancelado'
        WHERE pedido_id = v_pedido_id;

        RAISE EXCEPTION
            'TESTE 3 FALHOU: alteração inválida de status foi aceita.';

    EXCEPTION
        WHEN raise_exception THEN
            IF SQLERRM LIKE 'TESTE 3 FALHOU:%' THEN
                RAISE;
            END IF;

            RAISE NOTICE 'TESTE 3 APROVADO: alteração de status rejeitada.';
    END;

    -- TESTE 4: permitir atualização sem alterar o status

    UPDATE operacional.pedidos
    SET canal_venda = 'loja_fisica'
    WHERE pedido_id = v_pedido_id;

    SELECT status_pedido
    INTO v_status
    FROM operacional.pedidos
    WHERE pedido_id = v_pedido_id;

    IF v_status <> 'entregue' THEN
        RAISE EXCEPTION
            'TESTE 4 FALHOU: status do pedido foi alterado indevidamente.';
    END IF;

    RAISE NOTICE 'TESTE 4 APROVADO: atualização de outro campo preserva o status.';

END;
$$;

ROLLBACK;
