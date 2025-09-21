import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from prompt import create_text_to_sql_prompt
from test_schema import test_schema


class Text2SQLGenerator:
    """
    자연어 기반 쿼리 생성기 클래스
    """
    model_path = "thenewth/EXAONE-4-2B-text2sql"
    # model_path = "LGAI-EXAONE/EXAONE-4.0-1.2B"
    def __init__(self, model_path: str = model_path, verbose: bool = False):
        """
        Text2SQLGenerator 초기화

        Args:
            model_path (str): 사용할 모델 경로 또는 이름
            verbose (bool): 상세 출력 여부
        """
        self.model_path = model_path
        self.verbose = verbose
        self.device = self._check_device()
        self.model, self.tokenizer = self._load_model()

    def _check_device(self) -> torch.device:
        """사용 가능한 디바이스를 확인하고 반환"""
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        if self.verbose:
            print(f"사용 디바이스: {device}")
        return device

    def _load_model(self) -> tuple[AutoModelForCausalLM, AutoTokenizer]:
        """
        모델과 토크나이저를 로드하고, 모델을 선택한 디바이스로 이동

        Returns:
            tuple: (모델, 토크나이저)
        """
        if self.verbose:
            print(f"모델 로딩 중: {self.model_path}")

        model = AutoModelForCausalLM.from_pretrained(self.model_path)
        tokenizer = AutoTokenizer.from_pretrained(self.model_path)

        # 모델을 선택한 디바이스로 이동
        model = model.to(self.device)

        if self.verbose:
            print("모델 로딩 완료")

        return model, tokenizer

    def generate(self, db_type: str, schema: str, question: str, max_new_tokens: int = 1000) -> str:
        """
        주어진 프롬프트를 사용하여 SQL 쿼리를 생성

        Args:
            question (str): SQL 쿼리를 생성하기 위해 유저가 입력한 텍스트 프롬프트
            max_new_tokens (int): 생성할 최대 토큰 수

        Returns:
            str: 생성된 SQL 쿼리
        """
        prompt = create_text_to_sql_prompt(db_type, schema, question)
        # 입력 프롬프트를 토크나이즈하고 선택한 디바이스로 이동
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)
        
        # 모델을 사용해 SQL 쿼리 생성
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                do_sample=True,
                temperature=0.1 # 창의성보다 정확성이 중요
            )

        # 생성된 토큰을 문자열로 디코딩
        generated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        if self.verbose:
            print(f"Generated Text: {generated_text}")
        # [sql]태그 이후의 텍스트를 SQL 쿼리로 추출
        if "[sql]" in generated_text:
            sql_query = generated_text.split("[sql]")[1].strip()
        else:
            sql_query = "SQL 쿼리를 생성하지 못했습니다."
        if self.verbose:
            print(f"sql_query: {sql_query}")
        return sql_query


if __name__ == "__main__":
    generator = Text2SQLGenerator(verbose=True)
    question = "각 카테고리별로 상품의 평균 가격과 상품 개수를 평균 가격이 높은 순으로 조회하세요."
    sql = generator.generate(test_schema, question)
    # print(f"Generated SQL: {sql}")