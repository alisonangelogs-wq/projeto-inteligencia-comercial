BEGIN;

CREATE OR REPLACE FUNCTION operacional.fn_proteger_status_pedido()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_devolucao_id BIGINT;
BEGIN
    IF OLD.status_pedido = 'entregue'
       AND NEW.status_pedido <> 'entregue' THEN

        SELECT d.devolucao_id
        INTO v_devolucao_id
        FROM operacional.devolucoes d
        JOIN operacional.itens_pedido ip
            ON ip.item_id = d.item_id
        WHERE ip.pedido_id = OLD.pedido_id
        LIMIT 1;

        IF FOUND THEN
            RAISE EXCEPTION
                'O pedido % possui devoluções registradas (devolução %). O status não pode deixar de ser entregue.',
                OLD.pedido_id,
                v_devolucao_id;
        END IF;

    END IF;

    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_proteger_status_pedido
ON operacional.pedidos;

CREATE TRIGGER trg_proteger_status_pedido
BEFORE UPDATE OF status_pedido
ON operacional.pedidos
FOR EACH ROW
EXECUTE FUNCTION operacional.fn_proteger_status_pedido();

COMMIT;
