# B9 REST

| Operation | HTTP method | Example URL | Typical success code |
|---|---|---|---|
| Create an order | POST | /orders | 201 Created |
| Read one order | GET | /orders/1001 | 200 OK |
| Update order status | PUT | /orders/1001 | 200 OK |
| Delete a draft order | DELETE | /orders/1001 | 204 No Content |

## REST with JSON vs SOAP with XML
1. REST uses plain HTTP methods and URLs per resource, usually with light JSON; SOAP wraps every call in an XML envelope and uses a WSDL contract.
2. REST is simpler, faster and easier to test in a browser; SOAP is heavier but has strict standards (security, transactions) used in older enterprise systems.
3. QuickDeal's report.json is the JSON format a REST response would use.
