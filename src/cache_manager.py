"""
In-memory and SQLite caching implementations.
Caching reduces API costs and speeds up responses for repeated identical inputs.
"""
import os
from langchain_core.globals import set_llm_cache
from langchain_core.caches import InMemoryCache
from langchain_community.cache import SQLiteCache

# Track the current active cache type so we don't redundantly re-initialize it
# on every Streamlit rerun if the user hasn't changed their selection.
_CURRENT_CACHE_TYPE = None

def enable_in_memory_cache():
    """
    Enables in-memory caching.
    The cache is stored directly in the server's RAM. 
    It is extremely fast, but all cached data will be lost if the application restarts.
    """
    global _CURRENT_CACHE_TYPE
    if _CURRENT_CACHE_TYPE != "In-Memory":
        print("Configuring LangChain to use InMemoryCache...")
        set_llm_cache(InMemoryCache())
        _CURRENT_CACHE_TYPE = "In-Memory"

def enable_sqlite_cache(database_path: str = ".langchain.db"):
    """
    Enables SQLite caching.
    The cache is stored in a file on the disk (default: .langchain.db). 
    It is slightly slower than RAM but survives application restarts.
    """
    global _CURRENT_CACHE_TYPE
    if _CURRENT_CACHE_TYPE != "SQLite":
        print(f"Configuring LangChain to use SQLiteCache at {database_path}...")
        # Create directory if it doesn't exist for the db path
        db_dir = os.path.dirname(database_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir)
            
        set_llm_cache(SQLiteCache(database_path=database_path))
        _CURRENT_CACHE_TYPE = "SQLite"

def disable_cache():
    """
    Disables all LLM caching.
    Every request will hit the OpenAI API directly.
    """
    global _CURRENT_CACHE_TYPE
    if _CURRENT_CACHE_TYPE != "None":
        print("Disabling LangChain caching...")
        set_llm_cache(None)
        _CURRENT_CACHE_TYPE = "None"

def configure_caching(cache_type: str):
    """
    Helper function for the Streamlit UI to safely set the cache type.
    Because Streamlit reruns the entire script on every user interaction, 
    this wrapper uses the global tracker to prevent conflicting registrations.
    
    Args:
        cache_type (str): Expected values are "None", "In-Memory", or "SQLite".
    """
    if cache_type == "In-Memory":
        enable_in_memory_cache()
    elif cache_type == "SQLite":
        enable_sqlite_cache()
    else:
        disable_cache()
