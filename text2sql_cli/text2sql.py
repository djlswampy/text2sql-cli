import torch
from transformers import AutoModelForCausalLM, AutoTokenizer


def check_device() -> torch.device:
    """사용 가능한 디바이스를 확인하고 반환"""
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"사용 디바이스: {device}")
    return device

def model_load(model_path: str, device: str) -> tuple[AutoModelForCausalLM, AutoTokenizer]:
    """
    모델과 토크나이저를 로드하고, 모델을 선택한 디바이스로 이동 (GPU 또는 CPU)

    Args:
        model_path (str): 모델의 경로
        device (str): 사용 가능한 디바이스 (cuda)
    
    Returns:
        model: 로드된 모델
        tokenizer: 로드된 토크나이저
    """
    model = AutoModelForCausalLM.from_pretrained(model_path)
    tokenizer = AutoTokenizer.from_pretrained(model_path) 
    # 모델을 선택한 디바이스로 이동 (GPU 또는 CPU)
    model = model.to(device)
    return model, tokenizer

def text_to_sql(
    model: AutoModelForCausalLM,
    tokenizer: AutoTokenizer,
    device: torch.device,
    prompt: str
) -> str:
    """
    주어진 프롬프트를 사용하여 SQL 쿼리를 생성

    Args:
        model (AutoModelForCausalLM): 로드된 모델
        tokenizer (AutoTokenizer): 로드된 토크나이저
        device (torch.device): 사용 가능한 디바이스 (GPU 또는 CPU)
        prompt (str): SQL 쿼리를 생성하기 위한 텍스트 프롬프트
    
    Returns:
        str: 생성된 SQL 쿼리
    """
    # 입력 프롬프트를 토크나이즈하고 선택한 디바이스(GPU/CPU)로 이동
    inputs = tokenizer(prompt, return_tensors="pt").to(device)
    # 모델을 사용해 SQL 쿼리 생성
    outputs = model.generate(**inputs, max_new_tokens=200)
    # 생성된 토큰을 사람이 읽을 수 있는 문자열로 디코딩하여 반환
    return tokenizer.decode(outputs[0], skip_special_tokens=True)
    # return tokenizer.decode(outputs[0], skip_special_tokens=True).split('<sql>')[1].split('</sql>')[0]



# todo 모델 경로를 사용자가 직접 설정할 수 있도록 구현. (설정 안 하면 기본 경로가 적용되도록)
model_path = "thenewth/EXAONE-4-2B-text2sql"

device = check_device()
model, tokenizer = model_load(model_path, device)
prompt = "Generate a SQL query to find the names of all employees in the 'Sales' department who have a salary greater than 50000."

print(text_to_sql(model, tokenizer, device, prompt))