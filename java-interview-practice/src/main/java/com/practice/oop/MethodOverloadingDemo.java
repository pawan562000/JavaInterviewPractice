package com.practice.oop;

public class MethodOverloadingDemo {
    public static void main(String args[]) {
   A aa= new A();
System.out.println(aa.display(5,10,11));
   
    }

    static class A
    {
        public int display(int a,int b)
        {
            int sum = a + b;
            return sum;
        }
        public int display(int a,int b,int c)
        {
            int sum = a+b+c;
            return sum;
        }
    }
}
