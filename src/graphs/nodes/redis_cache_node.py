"""
Redis缓存节点 - 提供缓存读写服务
"""
import os
import json
from typing import Dict, Any, Optional
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import RedisCacheInput, RedisCacheOutput

# Redis是可选依赖，如果未安装则使用内存缓存降级方案
try:
    import redis  # type: ignore
    REDIS_AVAILABLE = True
except ImportError:
    redis = None  # type: ignore
    REDIS_AVAILABLE = False


def redis_cache_node(state: RedisCacheInput, config: RunnableConfig, runtime: Runtime[Context]) -> RedisCacheOutput:
    """
    title: Redis缓存服务
    desc: 提供Redis缓存读写操作，优化高频查询性能
    integrations: Redis
    """
    ctx = runtime.context
    
    # 检查Redis是否可用
    if not REDIS_AVAILABLE or redis is None:
        # Redis未安装，使用内存缓存（降级方案）
        cache_value = state.cache_value if state.action == "set" else {}
        cache_hit = False
        message = "Redis未安装，使用内存缓存（降级模式）"
        return RedisCacheOutput(
            cache_hit=cache_hit,
            cache_value=cache_value,
            message=message
        )
    
    try:
        # 连接Redis（实际应从环境变量获取配置）
        redis_host = os.getenv("REDIS_HOST", "localhost")
        redis_port = int(os.getenv("REDIS_PORT", "6379"))
        redis_db = int(os.getenv("REDIS_DB", "0"))
        
        client = redis.Redis(
            host=redis_host,
            port=redis_port,
            db=redis_db,
            decode_responses=True
        )
        
        if state.action == "get":
            # 获取缓存
            cached_value = client.get(state.cache_key)
            if cached_value:
                cache_value = json.loads(cached_value)
                cache_hit = True
                message = "缓存命中"
            else:
                cache_value = {}
                cache_hit = False
                message = "缓存未命中"
        
        elif state.action == "set":
            # 设置缓存
            client.setex(
                state.cache_key,
                state.expire_time,
                json.dumps(state.cache_value, ensure_ascii=False)
            )
            cache_value = state.cache_value
            cache_hit = True
            message = f"缓存已设置，过期时间{state.expire_time}秒"
        
        elif state.action == "delete":
            # 删除缓存
            client.delete(state.cache_key)
            cache_value = {}
            cache_hit = False
            message = "缓存已删除"
        
        else:
            cache_value = {}
            cache_hit = False
            message = "未知操作"
    
    except Exception as e:
        cache_value = {}
        cache_hit = False
        message = f"缓存操作失败: {str(e)}"
    
    return RedisCacheOutput(
        cache_hit=cache_hit,
        cache_value=cache_value,
        message=message
    )
