package com.practice.collections;

import java.util.*;
public class SortEmployeeComparator {
    public static void main(String args[]) {
      
      List<Employee> list= new ArrayList<>();
      list.add(new Employee(1,"pawan",500000));
      list.add(new Employee(3,"rahul",200000));
      list.add(new Employee(2,"vinay",700000));
      list.add(new Employee(5,"aman",900000));
      Collections.sort(list,new IdCompare());
     
    //  for(int i=0;i<list.size();i++)
    //  {
    //      System.out.println(list.get(i));
    //  }
    //  for(Employee aa : list)
    //  {
    //   System.out.println(aa);   
    //  }
    
    Iterator itr = list.iterator();
    while(itr.hasNext())
    {
        Employee nm = (Employee)itr.next();
      System.out.println(nm.getName());
    }
    
    //  System.out.println(list);
    }

    static class IdCompare implements Comparator<Employee>
    {
        @Override
        public int compare(Employee a , Employee b)
        {
           // return a.getId() - b.getId();
            return a.getName().compareTo(b.getName());
        }
    }
    static class Employee
    {
        private int id;
        private String name;
        private long salary;

        Employee(int id,String name,long salary)
        {
            this.id=id;
            this.name=name;
            this.salary=salary;
        }

        public int getId()
        {
            return id;
        }
        public void setId(int id)
        {
            this.id=id;
        }

         public String getName()
        {
            return name;
        }
        public void setName(String name)
        {
            this.name=name;
        }

         public long getSalary()
        {
            return salary;
        }
        public void setSalary(long salary)
        {
            this.salary=salary;
        }

        public String toString()
        {
            return "[ " + id +" ," + name +" ," + salary + " ]"; 
        }
    }
}
