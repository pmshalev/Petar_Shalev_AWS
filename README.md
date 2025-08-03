# AWS JSON Processor

Автор: Петър Шалев

## Описание на проекта

Това е AWS базирана услуга, която предоставя публичен API endpoint за приемане на JSON обекти. В зависимост от съдържанието на JSON-а, той се обработва по различен начин:

- Ако `valid` е `true`, обектът се изпраща по имейл.
- Ако `valid` е `false`, обектът се записва в DynamoDB таблица с активиран TTL.

След изтичане на TTL (30 минути), обектът се изтрива и се изпраща имейл със статистика за времето, което е прекарал в таблицата.

## Използвани AWS услуги

- API Gateway – за приемане на заявки от клиенти
- AWS Lambda – две функции:
  - Една за проверка на JSON и последваща обработка
  - Втора, която реагира на изтриване от DynamoDB чрез Stream
- Amazon DynamoDB – използва се като таблица с TTL и Single Table Design
- DynamoDB Streams – засича кога се изтрива елемент от таблицата
- Amazon SES – за изпращане на имейли

## Алтернативни реализации

- Вместо API Gateway и Lambda може да се използва AWS App Runner или Amazon Elastic Beanstalk.
- Вместо SES може да се използва SNS с HTTP subscriber.
- Вместо DynamoDB може да се използва S3 или Amazon SQS за записване и задържане на събития.

## Очаквани месечни разходи (без Free Tier)

Регион: eu-central-1  
Брой заявки: приблизително 3 милиона месечно

| Услуга         | Обем                 | Приблизителна цена |
|----------------|----------------------|---------------------|
| API Gateway    | 3 млн заявки         | $3.00               |
| Lambda         | 3 млн извиквания     | $0.60               |
| DynamoDB       | ~1 млн записи        | $1.30               |
| DynamoDB TTL   | включено             | $0.00               |
| SES (имейли)   | 100,000 имейла       | $10.00              |
| Общо:          |                      | ~15.00 USD/месец    |

## Архитектура на решението

- Клиентът изпраща JSON към API Gateway
- Lambda функция валидира JSON-а:
  - Ако е валиден – изпраща имейл чрез SES
  - Ако е невалиден – записва го в DynamoDB с TTL
- DynamoDB Stream активира втора Lambda при изтриване
- Втората Lambda изпраща имейл със статистика

## Тестове

Проектът съдържа snapshot тест на AWS CDK стека.

## Инструкции за разгръщане

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cd infrastructure
cdk deploy
```

## Примери за входни данни

Валиден JSON:

```json
{
  "valid": true,
  "value": 12,
  "description": "5W40 motor oil",
  "buyer": "Hristo"
}
```

Невалиден JSON:

```json
{
  "valid": false,
  "value": 0,
  "description": "Hacker attack",
  "buyer": "Nobody"
}
```
