import logging
import sys

from src.collector import get_brapi_b3_data
from src.transformer import transform_data
from src.loader import load_to_db
from src.alerter import verify_variation

logger = logging.getLogger(__name__)


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    try:
        logger.info("Coletando dados da B3...")
        df = get_brapi_b3_data()
        logger.info("Dados coletados: %d linhas.", len(df))

        logger.info("Transformando dados...")
        transformed_df = transform_data(df)

        logger.info("Salvando dados no banco...")
        load_to_db(transformed_df)

        logger.info("Verificando variações acima de 5%%...")
        verify_variation(transformed_df)

        logger.info("Pipeline concluído com sucesso.")
    except Exception:
        logger.exception("Pipeline falhou.")
        sys.exit(1)


if __name__ == "__main__":
    main()
