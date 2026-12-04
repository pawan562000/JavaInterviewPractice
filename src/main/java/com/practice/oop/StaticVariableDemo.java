package com.practice.oop;

class MyClass {
      int x;
      int y;
      static String name = "Pawan Yadav";
      
      MyClass(int a,int b)
      {
          this.x=a;
          this.y=b;
      }
      public void display()
      {
          System.out.println(x+ y + " "+name);
      }
    }
public class StaticVariableDemo
{
    public static void main(String[] args)
    {
        MyClass obj = new MyClass(5,10);
        obj.display();
        obj.display();
    }
}