function ddraw
    %%
    global d;
    global BB;
    global f;
    global lambda;
    global Tx;
    global Rx;
    global cor_z;
%     global MTS_ele_num;
    global Nx
    global Ny
    
global  cor_ris1_x;
global  cor_ris1_y;
global  cor_ris1_z;

% Definition of x, y, z coordinates for metasurface 2.
global  cor_ris2_x;
global  cor_ris2_y;
global  cor_ris2_z;

% Definition of x, y, z coordinates for metasurface 3.
global  cor_ris3_x;
global  cor_ris3_y;
global  cor_ris3_z;

% Definition of x, y, z coordinates for metasurface 4.
global  cor_ris4_x;
global  cor_ris4_y;
global  cor_ris4_z;
    
    global  temp;
    global start_z;
    
    global center_ris1_x;
    global center_ris1_y;
    global center_ris1_z;
    
    global center_ris2_x;
    global center_ris2_y;
    global center_ris2_z;
    
    global center_ris3_x;
    global center_ris3_y;
    global center_ris3_z;
    
    global center_ris4_x;
    global center_ris4_y;
    global center_ris4_z;
    
    global dis_correct1;
    global dis_correct2;
    global dis_correct3;
    global dis_correct4;
    
    global dis_center_rx;
    global dis_center_tx;
    global R;
    
    global dis_g1
    global dis_g2
    global dis_u1
    global dis_u2
    global dis_u3
    global dis_h1
    global dis_h2
    global dis_h3
    global g1 g2 h1 h2 h3 u1 u2 u3
    global Nx
    global Ny
    global flag_need_dir_graph;
    global flag_deg
    global flag

    %%
    figure
    title("四超表面部署�?");
    for i = 1 : Nx
        for j = 1 : Nx
            plot3(cor_ris1_x(j), cor_ris1_y(j), cor_ris1_z(i),'r.');
            grid on;
            hold on;
        end
    end
    
    for i = 1 : Nx
        for j = 1 : Nx
            plot3(cor_ris2_x(j), cor_ris2_y(j), cor_ris2_z(i),'g.');
            grid on;
            hold on;
        end
    end
    
    for i = 1 : Nx
        for j = 1 : Nx
            plot3(cor_ris3_x(j), cor_ris3_y(j), cor_ris3_z(i),'m.');
            grid on;
            hold on;
        end
    end

    for i = 1 : Nx
        for j = 1 : Nx
            plot3(cor_ris4_x(j), cor_ris4_y(j), cor_ris4_z(i),'y.');
            grid on;
            hold on;
        end
    end

    axis equal
    plot3(Tx(1), Tx(2), Tx(3), 'b*');
    hold on;
    axis equal
    plot3(Rx(1), Rx(2), Rx(3), 'r*');
    hold on;
    axis equal
    plot3(center_ris1_x, center_ris1_y, center_ris1_z, 'k.');
    hold on;
    axis equal
    plot3(center_ris2_x, center_ris2_y, center_ris2_z, 'k.');
    axis equal
    xlim([3,7]);
    ylim([4,8]);
    zlim([0,2]);
    xlabel('x')
    ylabel('y')
    zlabel('z')
    
end