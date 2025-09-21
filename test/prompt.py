
def create_text_to_sql_prompt(db_type, schema, question):
    """
    Text-to-SQL 변환을 위한 프롬프트 생성
    """
    prompt = f"""
    당신은 자연어를 SQL 쿼리로 변환하는 전문 도구입니다. 
    사용자의 자연어 요청을 받으면 오직 SQL 쿼리만 생성해야 합니다.
    절대로 설명, 주석, 안내문 등의 추가 텍스트를 포함하지 마세요.
    DB 종류에 맞춰 효율적이고 정확한 쿼리를 생성하세요.

    다음 예시를 참고하세요:
    사용자: "모든 고객의 이름과 이메일을 가져와."
    응답: "SELECT name, email FROM customers;"
    사용자: "지난 30일 동안의 총 판매량을 계산해줘."
    응답: "SELECT SUM(sales_amount) FROM sales WHERE sale_date >= NOW() - INTERVAL '30 days';"
    사용자: "고객 테이블에서 25세 이상의 모든 고객을 선택해줘."
    응답: "SELECT * FROM customers WHERE age >= 25;"

    [DB 정보]
    {db_type}

    [DB 스키마]
    {schema}

    [사용자 입력 프롬프트]
    {question}

    [sql]
    """

    return prompt

