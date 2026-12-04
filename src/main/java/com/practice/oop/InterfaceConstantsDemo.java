package com.practice.oop;

public class InterfaceConstantsDemo {
    public static void main(String args[]) {
        B b = new B();
       b.test();
        System.out.println(b.a);
       System.out.println(A.x);
        
    }

    interface A
    {
        public  abstract void test();
        final int a=10;
        static int x=100;
    }
    static class B implements A
    {
        public void test()
        {
            System.out.println("interface implementation");
        }
    }
}
