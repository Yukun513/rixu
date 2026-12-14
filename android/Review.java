package cn.rixu.journal;

// 打卡时手机正在交互。仅跟踪交互状态改变，不存储应用明细。
final class Review {
    static final long LIMIT = 300000, WINDOW = 1800000;
    long since;
    boolean failed, offSeen;
    Review(long start) { since = start; }
    void change(long at, boolean interactive) {
        if (!interactive) {
            if (since >= 0 && at - since >= LIMIT) failed = true;
            since = -1;
            offSeen = true;
        } else if (since < 0) since = at;
    }
    String finish(long end, boolean complete) {
        if (failed || (since >= 0 && end - since >= LIMIT)) return "invalid";
        return !complete ? "pending" : offSeen ? "valid" : "unknown";
    }
}
