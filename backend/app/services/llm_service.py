import httpx
from fastapi import HTTPException

maxRequestAttempts = 3

modelOptions = [
  {
    "provider": "deepseek",
    "label": "DeepSeek Chat",
    "model": "deepseek-chat",
    "baseUrl": "https://api.deepseek.com/v1",
    "note": "OpenAI 兼容接口，适合通用生成。是否免费以官方额度政策为准。",
  },
  {
    "provider": "deepseek",
    "label": "DeepSeek Reasoner",
    "model": "deepseek-reasoner",
    "baseUrl": "https://api.deepseek.com/v1",
    "note": "推理更强，适合复杂写作和分析。是否免费以官方额度政策为准。",
  },
  {
    "provider": "openai",
    "label": "OpenAI GPT-4.1 mini",
    "model": "gpt-4.1-mini",
    "baseUrl": "https://api.openai.com/v1",
    "note": "OpenAI 官方模型，速度和成本较平衡。",
  },
  {
    "provider": "qwen",
    "label": "Qwen Turbo",
    "model": "qwen-turbo",
    "baseUrl": "https://dashscope.aliyuncs.com/compatible-mode/v1",
    "note": "阿里云通义千问兼容 OpenAI 接口。是否免费以官方额度政策为准。",
  },
  {
    "provider": "glm",
    "label": "GLM-4 Flash",
    "model": "glm-4-flash",
    "baseUrl": "https://open.bigmodel.cn/api/paas/v4",
    "note": "智谱兼容 OpenAI 接口。是否免费以官方额度政策为准。",
  },
]


def getModelOptions() -> list[dict]:
  return modelOptions


def generateText(
  apiKey: str | None,
  baseUrl: str,
  model: str,
  promptText: str,
  temperature: float,
) -> str:
  normalizedApiKey = (apiKey or "").strip()
  normalizedBaseUrl = baseUrl.strip().rstrip("/")
  normalizedModel = model.strip()

  if not normalizedApiKey:
    raise HTTPException(status_code=400, detail="请提供模型 API Key")

  if not normalizedBaseUrl:
    raise HTTPException(status_code=400, detail="请提供模型 Base URL")

  if not normalizedModel:
    raise HTTPException(status_code=400, detail="请提供模型名称")

  requestUrl = f"{normalizedBaseUrl}/chat/completions"
  payload = {
    "model": normalizedModel,
    "messages": [
      {
        "role": "user",
        "content": promptText,
      }
    ],
    "temperature": temperature,
  }

  response = requestModelApi(requestUrl=requestUrl, apiKey=normalizedApiKey, payload=payload)

  if response.status_code >= 400:
    raise HTTPException(status_code=502, detail=buildModelErrorMessage(response))

  responseData = response.json()
  resultText = extractMessageContent(responseData)

  if not resultText:
    raise HTTPException(status_code=502, detail="模型返回内容为空")

  return resultText


def requestModelApi(requestUrl: str, apiKey: str, payload: dict) -> httpx.Response:
  trustEnv = shouldUseEnvProxy(requestUrl)
  headers = {
    "Authorization": f"Bearer {apiKey}",
    "Content-Type": "application/json",
    "Connection": "close",
  }
  lastError: Exception | None = None

  for attempt in range(1, maxRequestAttempts + 1):
    try:
      with httpx.Client(timeout=120, trust_env=trustEnv) as client:
        return client.post(
          requestUrl,
          headers=headers,
          json=payload,
        )
    except httpx.ConnectTimeout as error:
      lastError = error

      if attempt == maxRequestAttempts:
        raise HTTPException(
          status_code=502,
          detail="连接模型接口超时，请检查 Base URL 是否正确、当前网络是否可访问该模型服务。若使用 OpenAI 官方地址，在当前网络环境下可能无法直连。",
        ) from error
    except httpx.ConnectError as error:
      lastError = error

      if attempt == maxRequestAttempts:
        raise HTTPException(
          status_code=502,
          detail=f"连接模型接口失败，请检查 Base URL 和网络连通性: {error}",
        ) from error
    except (httpx.RemoteProtocolError, httpx.ReadError, httpx.ReadTimeout) as error:
      lastError = error

      if attempt == maxRequestAttempts:
        raise HTTPException(
          status_code=502,
          detail=buildTransientNetworkErrorMessage(requestUrl, error),
        ) from error
    except httpx.HTTPError as error:
      raise HTTPException(status_code=502, detail=f"调用模型接口失败: {error}") from error

  raise HTTPException(status_code=502, detail=f"调用模型接口失败: {lastError}")


def shouldUseEnvProxy(requestUrl: str) -> bool:
  normalizedUrl = requestUrl.lower()
  return "api.openai.com" in normalizedUrl


def buildTransientNetworkErrorMessage(requestUrl: str, error: Exception) -> str:
  normalizedUrl = requestUrl.lower()

  if "api.deepseek.com" in normalizedUrl:
    return (
      "调用 DeepSeek 接口时连接被中途断开，系统已自动重试但仍失败。"
      "如果你当前开了全局代理，建议先尝试关闭代理后再调用 DeepSeek；"
      "如果仍失败，再检查当前网络与 DeepSeek 服务状态。"
    )

  return f"调用模型接口失败，连接在响应过程中被意外中断: {error}"


def buildModelErrorMessage(response: httpx.Response) -> str:
  try:
    responseData = response.json()
  except ValueError:
    return f"模型接口返回错误: {response.text}"

  errorData = responseData.get("error")

  if not isinstance(errorData, dict):
    return f"模型接口返回错误: {response.text}"

  errorMessage = str(errorData.get("message") or "").strip()
  errorCode = str(errorData.get("code") or "").strip()

  if "Insufficient Balance" in errorMessage or errorCode == "insufficient_balance":
    return "模型调用失败：当前账号余额不足或免费额度已用完。请到对应模型平台检查额度、充值，或切换到仍有可用额度的模型。"

  if errorCode in {"insufficient_quota", "quota_exceeded"} or "current quota" in errorMessage.lower() or "billing" in errorMessage.lower():
    return "模型调用失败：当前 OpenAI API 账号可用额度不足，或尚未开通有效的 API 计费。注意：ChatGPT 网页版会员和 OpenAI API 额度不是一回事，请到 OpenAI Platform 检查 billing、usage 和 API key 所属项目。"

  if errorCode in {"invalid_api_key", "incorrect_api_key"}:
    return "模型调用失败：API Key 无效，请检查你输入的 key 是否正确。"

  if errorCode == "invalid_request_error":
    return f"模型调用失败：请求参数不符合模型接口要求。原始信息：{errorMessage or response.text}"

  return f"模型接口返回错误: {errorMessage or response.text}"


def extractMessageContent(responseData: dict) -> str:
  choices = responseData.get("choices") or []

  if not choices:
    return ""

  message = choices[0].get("message") or {}
  content = message.get("content")

  if isinstance(content, str):
    return content.strip()

  if isinstance(content, list):
    textParts = []

    for item in content:
      if isinstance(item, dict) and item.get("type") == "text":
        textParts.append(item.get("text", ""))

    return "\n".join(part for part in textParts if part).strip()

  return ""
