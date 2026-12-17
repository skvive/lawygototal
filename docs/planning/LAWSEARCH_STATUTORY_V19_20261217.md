# LS-08 v1.9 법령 대조 및 조건부 도구
확인일 2026-12-17. 기존 산술 30종 유지. 추가 12개 중 5개는 확인된 공식 원문의 한정된 가정을 별도 조건부 시안에 구현, 1개는 관련 조문만 확인, 6개는 일반 산술로 분류. 전문가 검수나 실제 적용 판단은 완료되지 않음. 공개 및 색인 금지.

|기존 ID|분류|근거|제한|
|---|---|---|---|
|overtime|법령 조건부|근로기준법 제56조|150%는 일반 연장근로 예시; 야간/휴일/적용제외 별도|
|average_wage|법령 조건부|근로기준법 제2조·시행령 제2조|산정 제외기간 및 일 통상임금 하한 반영|
|severance_scenario|법령 조건부|퇴직급여법 제4·8조; 고용노동부|계속근로·주 소정근로시간 지급요건과 일평균임금 확정 필요|
|vat_scenario|법령 조건부|부가가치세법 제30·31조|일반 과세 10% 적용 시에만|
|rent_increase|법령 조건부|주택임대차보호법 제7조|5% 상한 비교값; 조례·기간·계약 유형 별도|
|compensation_share|관련 조문 확인, 산식 아님|민법 제396·763조|법원이 과실을 참작하므로 입력 비율은 가정만|
|fee_rate|일반 산술|특정 법정 수수료 없음|약정 및 대상 법령별 확인|
|installment_interest|일반 산술|이자제한법 제2조·최고이자율 규정 관련|총이자 균등 배분은 법정 상환 방식 아님|
|escrow_difference|일반 산술|특정 법정 정산 산식 없음|PG 계약·환불·정산 확인|
|deposit_ratio|일반 산술|특정 법정 반환율 없음|실제 반환 청구권과 구별|
|daily_cost|일반 산술|특정 법정 일비 없음|해당 비용 규정 별도 확인|
|remaining_debt|일반 산술|이자제한법·변제충당 규정 관련|이율·충당 순서·불법 이자 판단 제외|

## 공식 원문
- 근로기준법 제56조: https://www.law.go.kr/lsLinkCommonInfo.do?chrClsCd=010202&lsJoLnkSeq=1029728509
- 근로기준법 제2조: https://www.law.go.kr/LSW/lsInfoP.do?ancYnChk=0&chrClsCd=010202&efYd=20260820&lsiSeq=283457&urlMode=lsInfoP
- 근로자퇴직급여 보장법 제8조 · 고용노동부 계산기: https://1350.moel.go.kr/home/hp/retirementpaycal/retirementpaycal.jsp
- 부가가치세법 제30조·제31조: https://www.law.go.kr/LSW/lsInfoP.do?ancYnChk=0&chrClsCd=010202&efYd=20260102&lsiSeq=276117
- 주택임대차보호법 제7조: https://www.law.go.kr/lsInfoP.do?ancYnChk=0&chrClsCd=010202&efYd=20260102&lsiSeq=276291
- 평균임금 제외기간: https://www.law.go.kr/법령/근로기준법시행령/(35436,20250408)
- 퇴직급여법: https://www.law.go.kr/lsInfoP.do?lsId=009883
- 고용노동부 지급요건: https://1350.moel.go.kr/rtmview.do?id=1000326116
- 민법 과실상계: https://www.law.go.kr/lsLinkProc.do?joNo=039600000%5E074100000%5E075000000%5E076000000%5E076300000&lsNm=민법&mode=11
- 이자제한법: https://www.law.go.kr/lsInfoP.do?lsId=010404
- 최고이자율 개정: https://law.go.kr/LSW/lsRvsDocListP.do?chrClsCd=010202&lsId=010468&lsRvsGubun=all

Noindex 유지, 확인 체크 필수, 숫자 범위 검사, 브라우저 내 계산. 실제 법률 판단/과세 판정/청구 가능성 및 자격 판단 없음.