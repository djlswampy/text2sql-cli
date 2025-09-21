import torch
from transformers import AutoModelForCausalLM, AutoTokenizer


class Text2SQLGenerator:
    """
    Text-to-SQL 변환을 위한 쿼리  클래스
    """

    def __init__(self, model_path: str = "thenewth/EXAONE-4-2B-text2sql", verbose: bool = False):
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

    def generate(self, prompt: str, max_new_tokens: int = 200) -> str:
        """
        주어진 프롬프트를 사용하여 SQL 쿼리를 생성

        Args:
            prompt (str): SQL 쿼리를 생성하기 위한 텍스트 프롬프트
            max_new_tokens (int): 생성할 최대 토큰 수

        Returns:
            str: 생성된 SQL 쿼리
        """
        if self.verbose:
            print(f"SQL 생성 중: {prompt}")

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
    
        # todo : 출력값에서 쿼리 부분을 <sql> 태그로 감싸서 반환하도록 프롬프트 엔지니어링
        # todo : 만약 <sql> 태그가 제대로 반영되지 않는 경우 파인튜닝 고려
        # 입력 프롬프트 부분을 제거하고 생성된 부분만 반환
        sql_query = generated_text

        return sql_query

