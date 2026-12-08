-- =====================================================
-- PROJETO: INTELIGÊNCIA COMERCIAL
-- OBJETIVO: validar regras de devoluções
-- =====================================================

BEGIN;

-- =====================================================
-- 1. FUNÇÃO DE VALIDAÇÃO
-- =====================================================

CREATE OR REPLACE FUNCTION operacional.fn_validar_devolucao()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_quantidade_vendida INTEGER;
    v_quantidade_devolvida BIGINT;
    v_data_pedido DATE;
    v_status_pedido VARCHAR(30);
BEGIN

    -- Impede a transferência de uma devolução
    -- para outro item em uma atualização.
    IF TG_OP = 'UPDATE'
       AND NEW.item_id <> OLD.item_id THEN

        RAISE EXCEPTION
            'Não é permitido alterar o item de uma devolução.';
    END IF;

    -- Recupera os dados da venda e bloqueia
    -- o item durante a validação.
    SELECT
        ip.quantidade,
        p.data_pedido,
        p.status_pedido
    INTO
        v_quantidade_vendida,
        v_data_pedido,
        v_status_pedido
    FROM operacional.itens_pedido ip
    INNER JOIN operacional.pedidos p
        ON p.pedido_id = ip.pedido_id
    WHERE ip.item_id = NEW.item_id
    FOR UPDATE OF ip;

    IF NOT FOUND THEN
        RAISE EXCEPTION
            'Item % não encontrado.', NEW.item_id;
    END IF;

    -- Somente pedidos entregues podem ter devoluções.
    IF v_status_pedido <> 'entregue' THEN
        RAISE EXCEPTION
            'Devoluções permitidas somente para pedidos entregues.';
    END IF;

    -- A devolução não pode anteceder a venda.
    IF NEW.data_devolucao < v_data_pedido THEN
        RAISE EXCEPTION
            'A data da devolução não pode ser anterior à data do pedido.';
    END IF;

    -- Calcula a quantidade já devolvida.
    IF TG_OP = 'UPDATE' THEN

        SELECT COALESCE(SUM(quantidade_devolvida), 0)
        INTO v_quantidade_devolvida
        FROM operacional.devolucoes
        WHERE item_id = NEW.item_id
          AND devolucao_id <> OLD.devolucao_id;

    ELSE

        SELECT COALESCE(SUM(quantidade_devolvida), 0)
        INTO v_quantidade_devolvida
        FROM operacional.devolucoes
        WHERE item_id = NEW.item_id;

    END IF;

    -- Impede devoluções superiores à quantidade vendida.
    IF v_quantidade_devolvida + NEW.quantidade_devolvida
       > v_quantidade_vendida THEN

        RAISE EXCEPTION
            'Quantidade devolvida excede a quantidade vendida. Vendida: %, já devolvida: %, nova devolução: %.',
            v_quantidade_vendida,
            v_quantidade_devolvida,
            NEW.quantidade_devolvida;
    END IF;

    RETURN NEW;

END;
$$;

-- =====================================================
-- 2. GATILHO DE VALIDAÇÃO
-- =====================================================

DROP TRIGGER IF EXISTS trg_validar_devolucao
ON operacional.devolucoes;

CREATE TRIGGER trg_validar_devolucao
BEFORE INSERT OR UPDATE
ON operacional.devolucoes
FOR EACH ROW
EXECUTE FUNCTION operacional.fn_validar_devolucao();

COMMIT;
