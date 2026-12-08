BEGIN;

CREATE OR REPLACE FUNCTION operacional.fn_proteger_item_devolvido()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_quantidade_devolvida INTEGER;
BEGIN
    IF NEW.quantidade <> OLD.quantidade THEN

        SELECT COALESCE(SUM(quantidade_devolvida), 0)
        INTO v_quantidade_devolvida
        FROM operacional.devolucoes
        WHERE item_id = OLD.item_id;

        IF NEW.quantidade < v_quantidade_devolvida THEN
            RAISE EXCEPTION
                'A nova quantidade (%) é inferior à quantidade já devolvida (%).',
                NEW.quantidade,
                v_quantidade_devolvida;
        END IF;

    END IF;

    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_proteger_item_devolvido
ON operacional.itens_pedido;

CREATE TRIGGER trg_proteger_item_devolvido
BEFORE UPDATE OF quantidade
ON operacional.itens_pedido
FOR EACH ROW
EXECUTE FUNCTION operacional.fn_proteger_item_devolvido();

COMMIT;
