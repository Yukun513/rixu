package cn.rixu.journal;
public class ReviewTest {
    public static void main(String[] args) {
        Review a=new Review(0);
        assert a.finish(299999,false).equals("pending");
        assert a.finish(300000,false).equals("invalid");
        Review b=new Review(0);
        b.change(12000,false);
        b.change(120000,true);
        b.change(240000,false);
        assert b.finish(1800000,true).equals("valid");
        Review c=new Review(0);
        c.change(5000,false);
        c.change(300000,true);
        c.change(600000,false);
        assert c.finish(1800000,true).equals("invalid");
        Review d=new Review(0);
        d.change(20000,false);
        d.change(1799000,true);
        assert d.finish(1800000,true).equals("valid");
        System.out.println("Review tests passed");
    }
}
