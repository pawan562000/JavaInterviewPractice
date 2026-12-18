package com.practice.designpatterns;

public class SingletonPatternDemo {
    public static void main(String args[]) {
      
      Test t = Test.instance();
      
      Test t1 = Test.instance();
      System.out.println(t.hashCode());
      System.out.println(t1.hashCode());
      
    }

    static class Test
    {
        private static Test obj;

        private Test()
        {
            System.out.println("Singleton test class");
        }

        public static Test instance()
        {
            if(obj==null)
            {
                obj = new Test();
            }

                return obj;
        }
    }
}
