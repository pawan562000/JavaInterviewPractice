import java.util.*;
public class MethodOverridingDemo {
    public static void main(String args[]) {
      B b = new B();
      
      b.display(10);
      
    }
}
interface C
{
    public void display(int a);
}
 class A implements C
{
    public void display(int a)
    {
        System.out.println("PARENT CLASS - " + a);
    }
}
class B extends A
{
    public void display(int a)
    {
        System.out.println("CHILD CLASS - " +a);
    }
}