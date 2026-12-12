import re
def key(u):
    if not u: return None
    m=re.search(r'(pfbid\w+)',u) or re.search(r'/(?:videos|reel|photos?|posts)/(?:[^/]*/)?(\d{6,})',u) or re.search(r'fbid=(\d+)',u) or re.search(r'v=(\d+)',u)
    return m.group(1) if m else u.split('?')[0].rstrip('/')
