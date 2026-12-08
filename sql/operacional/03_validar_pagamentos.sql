-- =====================================================
-- PROJETO: INTELIGÊNCIA COMERCIAL
-- OBJETIVO: validar datas dos pagamentos
-- =====================================================

BEGIN;

CREATE OR REPLACE FUNCTION operacional.fn_validar_pagamento()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_data_pedido DATE;
BEGIN
    SELECT data_pedido
    INTO v_data_pedido
    FROM operacional.pedidos
    WHERE pedido_id = NEW.pedido_id
    FOR UPDATE;

    IF NOT FOUND THEN
        RAISE EXCEPTION
            'Pedido % não encontrado.',
            NEW.pedido_id;
    END IF;

    IF NEW.data_pagamento IS NOT NULL THEN

        IF NEW.data_pagamento < v_data_pedido THEN
            RAISE EXCEPTION
                'A data do pagamento não pode ser anterior à data do pedido.';
        END IF;

        IF NEW.data_pagamento > DATE '2026-12-07' THEN
            RAISE EXCEPTION
                'A data do pagamento ultrapassa o período de análise.';
        END IF;

    END IF;

    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_validar_pagamento
ON operacional.pagamentos;

CREATE TRIGGER trg_validar_pagamento
BEFORE INSERT OR UPDATE
ON operacional.pagamentos
FOR EACH ROW
EXECUTE FUNCTION operacional.fn_validar_pagamento();

-- =====================================================
-- VALIDAR ALTERAÇÃO DA DATA DO PEDIDO
-- =====================================================

CREATE OR REPLACE FUNCTION operacional.fn_validar_data_pedido()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_pagamento_invalido BIGINT;
BEGIN
    IF NEW.data_pedido <> OLD.data_pedido THEN

        SELECT pagamento_id
        INTO v_pagamento_invalido
        FROM operacional.pagamentos
        WHERE pedido_id = NEW.pedido_id
          AND data_pagamento IS NOT NULL
          AND data_pagamento < NEW.data_pedido
        LIMIT 1;

        IF FOUND THEN
            RAISE EXCEPTION
                'A alteração da data do pedido invalida o pagamento %.',
                v_pagamento_invalido;
        END IF;

    END IF;

    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_validar_data_pedido
ON operacional.pedidos;

CREATE TRIGGER trg_validar_data_pedido
BEFORE UPDATE OF data_pedido
ON operacional.pedidos
FOR EACH ROW
EXECUTE FUNCTION operacional.fn_validar_data_pedido();

COMMIT;
